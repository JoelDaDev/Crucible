from ..models import Recipe
from .base import PackContext
from .common import data_path, full_id, resolve

COOKING = ("smelting", "blasting", "smoking", "campfire_cooking")


def generate(ctx: PackContext, recipes: list[Recipe]) -> None:
    """Write one file per recipe. Incomplete recipes stop the export with a message.

    Minecraft matches ingredients by item type only. One of the project's own items therefore
    works as an ingredient, but so does anything else with the same base item.
    """
    for recipe in recipes:
        ctx.data.write_json(data_path(ctx, "recipe", recipe.id), build(ctx, recipe))


def build(ctx: PackContext, recipe: Recipe) -> dict:
    owner = f'Recipe "{recipe.name}"'

    def ingredient(ref: str) -> str:
        return ref_id if (ref_id := full_id(ref)).startswith("#") else resolve(ctx, ref, owner)["id"]

    def required(ref: str, label: str) -> str:
        if not ref.strip():
            raise ValueError(f"{owner} has no {label}")
        return ref

    def result(ref: str, count: int = 1) -> dict:
        stack = resolve(ctx, required(ref, "result"), owner)
        limit = stack.get("components", {}).get("minecraft:max_stack_size", 64)
        if stack["id"].startswith("minecraft:diamond_") and "components" in stack:
            limit = 1  # armor pieces
        if count > limit:
            raise ValueError(f"{owner} makes {count} at once, but {ref} only stacks to {limit}")
        return {**stack, "count": count}

    if recipe.type == "shaped":
        rows = [[ref.strip() for ref in recipe.pattern[i:i + 3]] for i in (0, 3, 6)]
        used_rows = [y for y in range(3) if any(rows[y])]
        used_columns = [x for x in range(3) if any(row[x] for row in rows)]
        if not used_rows:
            raise ValueError(f"{owner} has an empty pattern")
        # Cut off empty edges, so that small recipes work anywhere in the grid.
        rows = [
            row[used_columns[0]:used_columns[-1] + 1] for row in rows[used_rows[0]:used_rows[-1] + 1]
        ]
        letters: dict[str, str] = {}
        for ref in (ref for row in rows for ref in row if ref):
            letters.setdefault(ingredient(ref), "ABCDEFGHI"[len(letters)])
        return {
            "type": "minecraft:crafting_shaped",
            "pattern": ["".join(letters[ingredient(ref)] if ref else " " for ref in row) for row in rows],
            "key": {letter: item for item, letter in letters.items()},
            "result": result(recipe.result, recipe.resultCount),
        }

    if recipe.type == "shapeless":
        ingredients = [ingredient(ref) for ref in recipe.ingredients if ref.strip()]
        if not 1 <= len(ingredients) <= 9:
            raise ValueError(f"{owner} needs 1 to 9 ingredients, not {len(ingredients)}")
        return {
            "type": "minecraft:crafting_shapeless",
            "ingredients": ingredients,
            "result": result(recipe.result, recipe.resultCount),
        }

    if recipe.type == "smithing_transform":
        optional = {"template": recipe.smithTemplate, "addition": recipe.smithAddition}
        return {
            "type": "minecraft:smithing_transform",
            "base": ingredient(required(recipe.smithBase, "base")),
            **{key: ingredient(ref) for key, ref in optional.items() if ref.strip()},
            "result": result(recipe.smithResult),
        }

    output = {
        "type": f"minecraft:{recipe.type}",
        "ingredient": ingredient(required(recipe.ingredient, "ingredient")),
    }
    if recipe.type in COOKING:
        return {
            **output,
            "result": result(recipe.result),
            "experience": recipe.experience,
            "cookingtime": recipe.cookingTime,
        }
    return {**output, "result": result(recipe.result, recipe.resultCount)}  # stonecutting
