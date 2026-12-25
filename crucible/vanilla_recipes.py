"""Finds the vanilla recipes that Minecraft can't tell apart from one of the project's recipes.

Two recipes clash if there are items that both accept, so tags and alternatives are compared by the
items in them. Not covered are recipes that depend on an item's data, such as cloning books or
repairing tools, and stonecutting, where the player picks the result.
"""

from collections import defaultdict

Items = frozenset[str]  # what one slot accepts; nothing for an empty slot
EMPTY: Items = frozenset()
COOKING = ("smelting", "blasting", "smoking", "campfire_cooking")
SMITHING_SLOTS = ("template", "base", "addition")


class VanillaRecipes:
    def __init__(self, source: dict) -> None:
        """`source` is Dripstone's recipe file: `recipes` as in the game, and `item_tags`."""
        self.tags = {
            f"#{full(tag)}": frozenset(map(full, items)) for tag, items in source["item_tags"].items()
        }
        # (kind, number of slots) -> [(recipe ID, slots)]. Only recipes of the same kind can clash.
        self.recipes: dict[tuple, list[tuple[str, tuple[Items, ...]]]] = defaultdict(list)
        for name, recipe in source["recipes"].items():
            for kind, slots in self.read(recipe):
                self.recipes[kind].append((full(name), slots))

    def clashes(self, recipe_id: str, recipe: dict) -> list[str]:
        """IDs of the vanilla recipes that clash. `recipe` is what the generator writes."""
        found = {}
        for kind, slots in self.read(recipe):
            shapeless = ("shapeless", sum(1 for slot in slots if slot))
            if kind[0] == "shaped":
                mirrored = tuple(slot for i in range(0, len(slots), kind[1]) for slot in slots[i:i + kind[1]][::-1])
                found |= {name: None for name, other in self.recipes[kind]
                          if fits(slots, other) or fits(mirrored, other)}
                found |= {name: None for name, other in self.recipes[shapeless] if fits_any_order(slots, other)}
            elif kind[0] == "shapeless":
                found |= {name: None for other_kind, others in self.recipes.items()
                          if other_kind[0] in ("shaped", "shapeless")
                          for name, other in others if fits_any_order(slots, other)}
            else:
                found |= {name: None for name, other in self.recipes[kind] if fits(slots, other)}
        found.pop(recipe_id, None)  # a recipe with the same ID replaces the vanilla one
        return list(found)

    def items(self, ref: str | list[str] | None) -> Items:
        if ref is None:
            return EMPTY
        if isinstance(ref, list):
            return EMPTY.union(*map(self.items, ref))
        # An unknown tag comes from another pack. It only equals itself.
        return self.tags.get(ref, frozenset([ref]))

    def read(self, recipe: dict):
        """Yield (kind, slots) for every form of a recipe. Several have an optional number of items."""
        kind = recipe["type"].removeprefix("minecraft:")
        if kind == "crafting_shaped":
            rows = [[self.items(recipe["key"].get(letter)) for letter in row] for row in recipe["pattern"]]
            yield ("shaped", len(rows[0]), len(rows)), tuple(slot for row in rows for slot in row)
        elif kind == "crafting_decorated_pot":
            back, left, right, front = (self.items(recipe[side]) for side in ("back", "left", "right", "front"))
            yield ("shaped", 3, 3), (EMPTY, back, EMPTY, left, EMPTY, right, EMPTY, front, EMPTY)
        elif kind in ("crafting_imbue", "crafting_special_mapextending"):
            around, center = self.items(recipe["material"]), self.items(recipe.get("source", recipe.get("map")))
            yield ("shaped", 3, 3), (*[around] * 4, center, *[around] * 4)
        elif kind == "crafting_shapeless":
            yield self.shapeless(recipe["ingredients"])
        elif kind == "crafting_transmute":
            count = recipe.get("material_count", {})
            for number in range(count.get("min", 1), count.get("max", 1) + 1):
                yield self.shapeless([recipe["input"], *[recipe["material"]] * number])
        elif kind == "crafting_dye":
            for number in range(1, 9):
                yield self.shapeless([recipe["target"], *[recipe["dye"]] * number])
        elif kind == "crafting_special_firework_rocket":
            for number in range(1, 4):
                yield self.shapeless([recipe["shell"], *[recipe["fuel"]] * number])
        elif kind == "crafting_special_firework_star":
            for number in range(1, 9):
                yield self.shapeless([recipe["fuel"], *[recipe["dye"]] * number])
        elif kind in COOKING:
            yield (kind,), (self.items(recipe["ingredient"]),)
        elif kind in ("smithing_transform", "smithing_trim"):
            yield ("smithing",), tuple(self.items(recipe.get(slot)) for slot in SMITHING_SLOTS)

    def shapeless(self, ingredients: list) -> tuple[tuple, tuple[Items, ...]]:
        return ("shapeless", len(ingredients)), tuple(map(self.items, ingredients))


def full(name: str) -> str:
    return name if ":" in name else f"minecraft:{name}"


def overlap(a: Items, b: Items) -> bool:
    return not a.isdisjoint(b) if a and b else a == b


def fits(a: tuple[Items, ...], b: tuple[Items, ...]) -> bool:
    return all(map(overlap, a, b))


def fits_any_order(a: tuple[Items, ...], b: tuple[Items, ...]) -> bool:
    """Whether every slot of `a` can be paired with a different one of `b`."""
    a, b = [slot for slot in a if slot], [slot for slot in b if slot]
    if len(a) != len(b):
        return False
    partner: dict[int, int] = {}  # position in b -> position in a

    def pair(i: int, tried: set[int]) -> bool:
        for j, slot in enumerate(b):
            if j not in tried and overlap(a[i], slot):
                tried.add(j)
                if j not in partner or pair(partner[j], tried):
                    partner[j] = i
                    return True
        return False

    return all(pair(i, set()) for i in range(len(a)))
