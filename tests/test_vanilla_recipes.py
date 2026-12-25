import httpx
import pytest

from crucible import gamedata
from crucible.checks import check_project
from crucible.gamedata import parse_recipes
from crucible.models import Project
from crucible.vanilla_recipes import VanillaRecipes
from test_checks import LISTS, entry, png

PNG = png(16, 16)["data"]
DYES = {"dyes": ["red_dye", "blue_dye"]}
SOURCE = {
    "recipes": {
        "stick": {"type": "minecraft:crafting_shaped", "key": {"#": "#minecraft:planks"}, "pattern": ["#", "#"]},
        "axe": {"type": "minecraft:crafting_shaped", "key": {"X": "minecraft:iron_ingot", "#": "minecraft:stick"},
                "pattern": ["XX", "X#", " #"]},
        "flint_and_steel": {"type": "minecraft:crafting_shapeless",
                            "ingredients": ["minecraft:iron_ingot", "minecraft:flint"]},
        "bed": {"type": "minecraft:crafting_shapeless",
                "ingredients": [["minecraft:red_bed", "minecraft:blue_bed"], "minecraft:red_dye"]},
        "boots_dyed": {"type": "minecraft:crafting_dye", "dye": "#minecraft:dyes", "target": "minecraft:boots"},
        "glass": {"type": "minecraft:smelting", "ingredient": "#minecraft:sand"},
        "slab": {"type": "minecraft:stonecutting", "ingredient": "minecraft:stone"},
        "sword": {"type": "minecraft:smithing_transform", "template": "minecraft:upgrade",
                  "base": "minecraft:diamond_sword", "addition": "minecraft:netherite_ingot"},
        "repair_item": {"type": "minecraft:crafting_special_repairitem"},
    },
    "item_tags": DYES | {"planks": ["oak_planks", "birch_planks"], "sand": ["sand", "red_sand"]},
}


def shaped(*rows):
    return {"type": "shaped", "pattern": [ref for row in rows for ref in row] + [""] * (9 - 3 * len(rows))}


def shapeless(*ingredients):
    return {"type": "shapeless", "ingredients": list(ingredients)}


def check(recipe, recipes=VanillaRecipes(SOURCE), namespace="p", id="zzz"):
    lists = LISTS | {"items": []}  # the IDs are not the point here
    project = Project(name="P", namespace=namespace, items=[entry("gem", texture={"filename": "a.png", "data": PNG})],
                      recipes=[entry(id, **{"result": "stick"} | recipe)])
    return check_project(project, lists, recipes)


I, S = "iron_ingot", "stick"


@pytest.mark.parametrize("recipe, vanilla", [
    (shaped(["oak_planks", "", ""], ["birch_planks", "", ""]), "stick"),
    (shaped(["", "", "#planks"], ["", "", "#planks"]), "stick"),
    (shapeless("oak_planks", "oak_planks"), "stick"),
    (shaped([I, I, ""], [S, I, ""], [S, "", ""]), "axe"),  # mirrored
    (shaped(["flint", "", ""], ["", I, ""]), "flint_and_steel"),
    (shapeless(I, "p:gem"), "flint_and_steel"),  # custom items are flint
    (shapeless("red_dye", "blue_bed"), "bed"),
    (shapeless("blue_dye", "boots", "red_dye"), "boots_dyed"),
    ({"type": "smelting", "ingredient": "red_sand"}, "glass"),
    ({"type": "smithing_transform", "smithTemplate": "upgrade", "smithBase": "diamond_sword",
      "smithAddition": "netherite_ingot", "smithResult": "stick"}, "sword"),
])
def test_clashes(recipe, vanilla):
    [problem] = check(recipe)["problems"]
    assert problem["level"] == "warning" and problem["category"] == "recipes"
    assert f"fit the vanilla recipe minecraft:{vanilla}, and that one wins" in problem["message"]
    assert ("flint here" in problem["message"]) == ("p:gem" in str(recipe))


@pytest.mark.parametrize("recipe", [
    shaped(["oak_planks", "oak_planks", ""]),
    shaped(["oak_planks", "", ""], ["", "", ""], ["oak_planks", "", ""]),
    shapeless("oak_planks"),
    shapeless("red_dye", "red_dye"),  # two slots of the bed recipe, but no bed
    shapeless("boots"),
    shapeless("#other:tag", "flint"),
    {"type": "blasting", "ingredient": "sand"},
    {"type": "stonecutting", "ingredient": "stone"},
    {"type": "smithing_transform", "smithBase": "diamond_sword", "smithResult": "stick"},
])
def test_no_clash(recipe):
    assert [p for p in check(recipe)["problems"] if "vanilla recipe" in p["message"]] == []


def test_replacing_a_vanilla_recipe_is_not_a_clash():
    recipe = shapeless("oak_planks", "oak_planks")
    assert check(recipe, namespace="minecraft", id="stick")["problems"] == []


def test_several_clashes_are_counted():
    source = SOURCE | {"recipes": {"a": SOURCE["recipes"]["stick"], "b": SOURCE["recipes"]["stick"]}}
    [problem] = check(shapeless("#planks", "#planks"), VanillaRecipes(source))["problems"]
    assert "minecraft:a (and 1 more), and that one wins" in problem["message"]


@pytest.mark.parametrize("namespace, id, wins", [
    ("p", "stica", True), ("p", "sticz", False), ("p", "stick", False), ("a", "stick", True), ("a", "z", False),
])
def test_the_first_name_in_the_alphabet_wins(namespace, id, wins):
    [problem] = check(shapeless("oak_planks", "oak_planks"), namespace=namespace, id=id)["problems"]
    assert ("which stops working" in problem["message"]) == wins
    assert ("before stick in the alphabet" in problem["message"]) != wins


def test_missing_recipes_are_reported():
    assert not check(shapeless("dirt"), recipes=None)["recipesChecked"]
    assert check(shapeless("dirt"))["recipesChecked"]


def test_download(monkeypatch, tmp_path):
    calls = []

    def get(url, **_):
        calls.append(url)
        return httpx.Response(200, json=SOURCE, request=httpx.Request("GET", url))

    monkeypatch.setenv("CRUCIBLE_GAMEDATA_DIR", str(tmp_path))
    monkeypatch.setattr(gamedata.httpx, "get", get)
    for _ in range(2):
        assert gamedata.load_recipes("26.4").recipes
    assert calls == [f"{gamedata.DEFAULT_URL}/26.4_recipes.json"]


@pytest.mark.parametrize("content", ["[]", "{}", "{", '{"recipes": {"a": {}}, "item_tags": {}}',
                                     '{"recipes": [], "item_tags": {}}'])
def test_damaged_files(content):
    with pytest.raises(ValueError):
        parse_recipes(content.encode())
