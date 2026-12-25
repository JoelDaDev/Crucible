"""Finds problems in a project before it is exported.

Errors are things that Minecraft would reject or that would not work; several of them stop the whole
world from loading. Warnings are things that work but are probably not intended.
"""

import gzip
import re
import zlib
from collections.abc import Iterator
from dataclasses import asdict, dataclass
from difflib import get_close_matches

from .exporter import ExportError, run_generators
from .generators import recipes as recipe_generator
from .generators.base import PackContext
from .generators.common import custom_model, equipment_pieces, full_id, piece_texture
from .models import Asset, Block, EquipmentSet, Item, Painting, Project, Recipe, Structure
from .vanilla_recipes import VanillaRecipes

ID = re.compile(r"[a-z0-9_.-]+:[a-z0-9_./-]+")
MAX_SPACING = 4096

TAG_LISTS = {"items": "item_tags", "biomes": "biome_tags"}
CHECKED_LISTS = {"blocks", "items", "biomes", "sound_events", *TAG_LISTS.values()}

# From #minecraft:replaceable: the block's tick function takes these for a broken block.
REPLACEABLE = {f"minecraft:{name}" for name in (
    "air", "water", "lava", "short_grass", "fern", "dead_bush", "bush", "short_dry_grass", "tall_dry_grass",
    "seagrass", "tall_seagrass", "fire", "soul_fire", "snow", "vine", "glow_lichen", "resin_clump", "light",
    "tall_grass", "large_fern", "structure_void", "void_air", "cave_air", "bubble_column", "warped_roots",
    "nether_sprouts", "crimson_roots", "leaf_litter", "hanging_roots",
)}


@dataclass
class Problem:
    level: str  # "error" or "warning"
    message: str
    category: str | None = None  # the Project list and the position in it
    index: int | None = None


Found = Iterator[tuple[str, str]]  # (level, message)


def check_project(
    project: Project, lists: dict[str, list[str]] | None, recipes: VanillaRecipes | None = None
) -> dict:
    """`lists` are the vanilla IDs of the project's version, or None if there are none."""
    checker = _Checker(project, lists or {}, recipes)
    problems = [
        Problem(level, message, category, index)
        for category, check in checker.categories.items()
        for index, entry in enumerate(getattr(project, category))
        for level, message in check(entry)
    ]

    # What the generators refuse can't be exported at all.
    can_export = True
    try:
        run_generators(PackContext(project))
    except ExportError as exc:
        can_export = False
        if not any(p.level == "error" and p.category == exc.generator for p in problems):
            problems.append(Problem("error", str(exc)))

    problems.sort(key=lambda problem: problem.level != "error")
    return {
        "problems": [asdict(problem) for problem in problems],
        "canExport": can_export,
        "idsChecked": all((lists or {}).get(key) for key in CHECKED_LISTS),
        "recipesChecked": recipes is not None or not project.recipes,
    }


class _Checker:
    def __init__(
        self, project: Project, lists: dict[str, list[str]], recipes: VanillaRecipes | None
    ) -> None:
        self.vanilla_recipes = recipes
        self.project = project
        self.version = project.version
        self.vanilla = {key: set(ids) for key, ids in lists.items() if ids}
        self.categories = {
            "blocks": self.block,
            "items": self.item,
            "recipes": self.recipe,
            "paintings": self.painting,
            "structures": self.structure,
            "equipmentSets": self.equipment,
        }
        # Everything in the project that exists as an item, and what it is.
        self.own: dict[str, list[str]] = {}
        for kind, ids in (
            ("item", [item.id for item in project.items]),
            ("block", [block.id for block in project.blocks]),
            ("armor piece", [f"{s.id}_{piece}" for s in project.equipmentSets for piece in equipment_pieces(s)]),
        ):
            for name in ids:
                self.own.setdefault(f"{project.namespace}:{name}", []).append(kind)
        self.seen_recipes: dict[object, Recipe] = {}

    # --- Shared -------------------------------------------------------------------------

    def reference(self, ref: str, field: str, key: str, *, own: bool = False, tags: bool = False,
                  unknown: str = "error") -> Found:
        """Check an ID typed into a field. Empty fields are fine here."""
        if not ref.strip():
            return
        ref = full_id(ref)
        is_tag = ref.startswith("#")
        if not ID.fullmatch(ref.removeprefix("#")) or (is_tag and not tags):
            yield "error", f"{field}: {ref} is not a valid ID"
        elif is_tag:
            yield from self.tag(ref, field, TAG_LISTS[key])
        elif ref.startswith(f"{self.project.namespace}:") and self.project.namespace != "minecraft":
            if not own:
                yield "error", f"{field}: {ref} has to be a vanilla ID"
            elif ref not in self.own:
                yield "error", f"{field}: {ref} is not in this project{self.suggest(ref, self.own)}"
        elif not ref.startswith("minecraft:"):
            yield "warning", f"{field}: {ref} only works together with the pack or mod it comes from"
        elif key in self.vanilla and ref not in self.vanilla[key] and not (own and ref in self.own):
            if key == "items" and ref in self.vanilla.get("blocks", ()):
                yield unknown, f"{field}: {ref} is a block that does not exist as an item"
            else:
                hint = self.suggest(ref, self.vanilla[key])
                yield unknown, f"{field}: {ref} does not exist in Minecraft {self.version}{hint}"

    def tag(self, ref: str, field: str, key: str) -> Found:
        name = ref.removeprefix("#")
        if name.startswith(f"{self.project.namespace}:") and self.project.namespace != "minecraft":
            yield "error", f"{field}: {ref} does not exist, because projects have no tags of their own"
        elif not name.startswith("minecraft:"):
            yield "warning", f"{field}: {ref} only works together with the pack or mod it comes from"
        elif key in self.vanilla and name not in self.vanilla[key]:
            hint = self.suggest(ref, [f"#{tag}" for tag in self.vanilla[key]])
            yield "error", f"{field}: {ref} does not exist in Minecraft {self.version}{hint}"

    @staticmethod
    def suggest(ref: str, known) -> str:
        match = get_close_matches(ref, known, n=1, cutoff=0.8)
        return f". Did you mean {match[0]}?" if match else ""

    def image(self, asset: Asset | None, field: str, ratio: tuple[int, int] = (1, 1)) -> Found:
        """Check a texture's type and its proportions (width, height)."""
        if asset is None:
            return
        size = png_size(asset.data)
        if size is None:
            yield "error", f"{field}: {asset.filename} is not a PNG image"
        elif size[0] * ratio[1] != size[1] * ratio[0]:
            shape = "square" if ratio == (1, 1) else f"{ratio[0]}:{ratio[1]}"
            yield "warning", f"{field}: {asset.filename} is {size[0]}×{size[1]} pixels, but should be {shape}"

    def model(self, entry: Block | Item) -> Found:
        """Check the files of an entry with a custom model."""
        if entry.model is None:
            yield "warning", "No custom model has been added"
            return
        try:
            model = custom_model(entry.model, None, "Model")
        except ValueError as exc:
            yield "error", str(exc)
            return
        textures = model.get("textures")
        values = textures.values() if isinstance(textures, dict) else ()
        if entry.texture is None and any(not str(value).startswith(("#", "minecraft:")) for value in values):
            yield "warning", "The model needs a texture, but none has been added"

    def shared_id(self, entry: Item | Block, kind: str) -> Found:
        kinds = self.own[f"{self.project.namespace}:{entry.id}"]
        if len(kinds) > 1 and kinds[0] != kind:
            yield "warning", (f"The {kinds[0]} with the same ID is used instead of this {kind} "
                              "in recipes and drops")

    # --- Categories ---------------------------------------------------------------------

    def block(self, block: Block) -> Found:
        yield from self.shared_id(block, "block")
        base = block.baseBlock.split("[")[0]
        yield from self.reference(base, "Base Block", "blocks")
        if base.strip() and full_id(base) in REPLACEABLE:
            yield "error", f"Base Block: a block based on {full_id(base)} disappears right after it is placed"
        yield from self.reference(block.drop, "Drop", "items", own=True)
        yield from self.reference(block.placeSound, "Place Sound", "sound_events", unknown="warning")
        if block.modelType == "custom":
            yield from self.model(block)
            yield from self.image(block.texture, "Texture")
            return
        sides = {side: getattr(block.textures, side) for side in type(block.textures).model_fields}
        if not any(sides.values()):
            yield "warning", "No texture has been added, so it looks like its base block"
        for side, asset in sides.items():
            yield from self.image(asset, f"{side.capitalize()} texture")

    def item(self, item: Item) -> Found:
        yield from self.shared_id(item, "item")
        if item.modelType == "custom":
            yield from self.model(item)
        elif item.texture is None:
            yield "warning", "No texture has been added, so it looks like flint"
        yield from self.image(item.texture, "Texture")

    def recipe(self, recipe: Recipe) -> Found:
        smithing = recipe.type == "smithing_transform"
        if recipe.type == "shaped":
            inputs = [(f"Row {i // 3 + 1}, column {i % 3 + 1}", ref) for i, ref in enumerate(recipe.pattern)]
        elif recipe.type == "shapeless":
            inputs = [(f"Ingredient {i + 1}", ref) for i, ref in enumerate(recipe.ingredients)]
        elif smithing:
            inputs = [("Template", recipe.smithTemplate), ("Base", recipe.smithBase),
                      ("Addition", recipe.smithAddition)]
        else:
            inputs = [("Ingredient", recipe.ingredient)]
        result = recipe.smithResult if smithing else recipe.result

        complete = True
        if not any(ref.strip() for _, ref in inputs):
            complete = False
            yield "error", "The recipe has no ingredients"
        elif smithing and not recipe.smithBase.strip():
            complete = False
            yield "error", "The recipe has no base"
        if not result.strip():
            complete = False
            yield "error", "The recipe has no result"

        found = [
            problem for field, ref in inputs
            for problem in self.reference(ref, field, "items", own=True, tags=True)
        ] + list(self.reference(result, "Result", "items", own=True))
        yield from dict.fromkeys(found)
        if not complete or any(level == "error" for level, _ in found):
            return

        try:
            output = recipe_generator.build(PackContext(self.project), recipe)
        except ValueError as exc:  # e.g. more than the result stacks to
            yield "error", str(exc)
            return
        signature = recipe_signature(output)
        if other := self.seen_recipes.get(signature):
            yield "warning", (f'Minecraft can\'t tell it apart from the recipe "{other.name}", so only one of '
                              "them works. All custom items count as flint here")
        else:
            self.seen_recipes[signature] = recipe
        if self.vanilla_recipes:
            recipe_id = f"{self.project.namespace}:{recipe.id}"
            clashes = self.vanilla_recipes.clashes(recipe_id, output)
            # If several recipes fit, Minecraft uses the first one in alphabetical order.
            stronger = [name for name in clashes if by_name(name) < by_name(recipe_id)]
            if clashes:
                first = min(stronger or clashes, key=by_name)
                others = f" (and {len(clashes) - 1} more)" if len(clashes) > 1 else ""
                own = any(full_id(ref) in self.own for _, ref in inputs)
                yield "warning", (
                    f"The same ingredients also fit the vanilla recipe {first}{others}, "
                    + (f"and that one wins. To win, this recipe's ID has to come before "
                       f"{first.partition(':')[2]} in the alphabet" if stronger else "which stops working for them")
                    + (". All custom items count as flint here" if own else "")
                )

    def painting(self, painting: Painting) -> Found:
        if painting.texture is None:
            yield "error", "No texture has been added"
        yield from self.image(painting.texture, "Texture", (painting.width, painting.height))

    def structure(self, structure: Structure) -> Found:
        if structure.nbt is None:
            yield "error", "No NBT file has been added"
        elif not is_structure(structure.nbt.data):
            yield "error", f"{structure.nbt.filename} is not a structure file"
        if structure.separation >= structure.spacing:
            yield "error", "Separation must be smaller than spacing"
        if structure.spacing > MAX_SPACING:
            yield "error", f"Spacing can't be more than {MAX_SPACING}"
        if not structure.biomes:
            yield "warning", "It never appears, because no biomes have been added"
        for biome in structure.biomes:
            yield from self.reference(biome, "Biomes", "biomes", tags=True)

    def equipment(self, equipment_set: EquipmentSet) -> Found:
        pieces = equipment_pieces(equipment_set)
        icons = {piece: piece_texture(equipment_set, piece) for piece in pieces}
        worn = {
            "Humanoid": (equipment_set.textureHumanoid, (2, 1)),
            "Humanoid Leggings": (equipment_set.textureHumanoidLeggings, (2, 1)),
        }
        if equipment_set.includeHorseArmor:
            worn["Horse armor model"] = (equipment_set.textureHorseArmorModel, (1, 1))

        missing = [piece.replace("_", " ") for piece, asset in icons.items() if asset is None]
        missing += [label.lower() for label, (asset, _) in worn.items() if asset is None]
        if missing:
            yield "warning", f"No texture for {', '.join(missing)}, so diamond armor is shown there"
        for piece, asset in icons.items():
            yield from self.image(asset, piece.replace("_", " ").capitalize())
        for label, (asset, ratio) in worn.items():
            yield from self.image(asset, label, ratio)


# --- File formats and recipes ---------------------------------------------------------------


def png_size(data: bytes) -> tuple[int, int] | None:
    if len(data) < 24 or not data.startswith(b"\x89PNG\r\n\x1a\n") or data[12:16] != b"IHDR":
        return None
    return int.from_bytes(data[16:20]), int.from_bytes(data[20:24])


def is_structure(data: bytes) -> bool:
    """Structure files are gzipped NBT with these lists in them."""
    try:
        content = gzip.decompress(data)
    except (OSError, EOFError, zlib.error):
        return False
    return content.startswith(b"\x0a") and all(name in content for name in (b"\x00\x04size", b"\x00\x06blocks"))


def by_name(recipe_id: str) -> tuple[str, str]:
    """Minecraft sorts IDs by their name first, then by their namespace."""
    namespace, _, name = recipe_id.partition(":")
    return name, namespace


def recipe_signature(output: dict):
    """Equal for recipes that Minecraft can't tell apart."""
    kind = output["type"]
    if "pattern" in output:
        rows = [tuple(output["key"].get(letter, "") for letter in row) for row in output["pattern"]]
        mirrored = [row[::-1] for row in rows]
        return kind, min(tuple(rows), tuple(mirrored))
    if "ingredients" in output:
        return kind, tuple(sorted(output["ingredients"]))
    if kind.endswith("stonecutting"):
        # The stonecutter offers every result, so only an identical result is a duplicate.
        return kind, output["ingredient"], str(output["result"])
    return kind, *(output.get(key, "") for key in ("ingredient", "template", "base", "addition"))
