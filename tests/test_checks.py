import gzip
import json
from pathlib import Path

import pytest

from crucible import gamedata
from crucible.checks import check_project
from crucible.generators import items
from crucible.models import Project
from crucible.vanilla_recipes import VanillaRecipes

SHOWCASE = Path(__file__).parent.parent / "examples/showcase/crucible_test.crucible.json"
LISTS = {
    "blocks": ["minecraft:stone", "minecraft:wall_torch", "minecraft:air", "minecraft:oak_log"],
    "items": ["minecraft:stone", "minecraft:stick", "minecraft:flint"],
    "biomes": ["minecraft:plains"],
    "sound_events": ["minecraft:block.stone.place"],
    "item_tags": ["minecraft:planks", "minecraft:enchantable/armor"],
    "biome_tags": ["minecraft:is_forest"],
}


def file(data=b"x", name="file"):
    return {"filename": name, "data": data}


def png(width=16, height=16):
    size = width.to_bytes(4) + height.to_bytes(4)
    return file(b"\x89PNG\r\n\x1a\n\0\0\0\rIHDR" + size, "a.png")


NBT = file(gzip.compress(b"\x0a\0\0\x09\0\x04size\x09\0\x06blocks"), "a.nbt")


def entry(id, **fields):
    return {"id": id, "name": id.title(), **fields}


def check(lists=LISTS, **project):
    return check_project(Project(name="P", namespace="p", **project), lists)


def messages(**project):
    return [(p["level"], p["message"]) for p in check(**project)["problems"]]


def test_only_the_intended_warnings_in_the_showcase():
    result = check_project(Project.model_validate_json(SHOWCASE.read_bytes()), None)
    assert result["canExport"] and not result["idsChecked"]
    assert [(p["level"], p["category"], p["index"]) for p in result["problems"]] == [
        ("warning", "blocks", 5), ("warning", "items", 7), ("warning", "equipmentSets", 1),
    ]


def test_an_empty_project_is_fine():
    assert check() == {"problems": [], "canExport": True, "idsChecked": True, "recipesChecked": True}


def block(**fields):
    return {"blocks": [entry("ore", textures={"top": png()}) | fields]}


def item(**fields):
    return {"items": [entry("gem", texture=png()) | fields]}


def recipe(**fields):
    return {"recipes": [entry("r", type="stonecutting", ingredient="stone", result="stick") | fields]}


def structure(**fields):
    return {"structures": [entry("s", nbt=NBT, biomes=["minecraft:plains"]) | fields]}


@pytest.mark.parametrize("project", [
    block(baseBlock="oak_log[axis=x]", drop="p:ore", placeSound="minecraft:block.stone.place"),
    item(), recipe(ingredient="#planks"), recipe(ingredient="#minecraft:enchantable/armor"), structure(biomes=["#minecraft:is_forest"]),
    item(modelType="custom", model=file(b'{"textures": {"0": "minecraft:block/stone", "1": "#0"}}'), texture=None),
    # The stonecutter lets you choose between results.
    {"recipes": [recipe()["recipes"][0], recipe(id="r2", result="flint")["recipes"][0]]},
])
def test_valid_entries(project):
    assert messages(**project) == []


@pytest.mark.parametrize("level, project, part", [
    ("error", block(baseBlock="stnoe"), "does not exist in Minecraft 26.1. Did you mean minecraft:stone?"),
    ("error", block(baseBlock="p:ore"), "has to be a vanilla ID"),
    ("error", block(baseBlock="air"), "disappears"),
    ("error", block(drop="wall_torch"), "is a block that does not exist as an item"),
    ("error", block(drop="p:orr"), "is not in this project. Did you mean p:ore?"),
    ("error", block(drop="#minecraft:logs"), "not a valid ID"),
    ("error", block(drop="Big Stone"), "not a valid ID"),
    ("warning", block(drop="other:gem"), "only works together with"),
    ("warning", block(placeSound="block.nope"), "does not exist"),
    ("warning", block(textures={}), "looks like its base block"),
    ("error", block(textures={"top": file(b"JFIF", "a.jpg")}), "Top texture: a.jpg is not a PNG"),
    ("warning", block(textures={"top": png(16, 32)}), "16×32 pixels, but should be square"),
    ("warning", item(texture=None), "looks like flint"),
    ("warning", item(modelType="custom"), "No custom model"),
    ("error", item(modelType="custom", model=file(b"{", "m.json")), "m.json is not valid JSON"),
    ("warning", item(modelType="custom", model=file(b'{"textures": {"0": "abc"}}'), texture=None), "needs a texture"),
    ("error", recipe(ingredient=""), "no ingredients"),
    ("error", recipe(result=""), "no result"),
    ("error", recipe(result="stnoe"), "Result: minecraft:stnoe does not exist"),
    ("error", recipe(resultCount=65), "stacks to 64"),
    ("error", recipe(type="smithing_transform", smithAddition="stick", smithResult="stone"), "no base"),
    ("error", {"paintings": [entry("a")]}, "No texture"),
    ("warning", {"paintings": [entry("a", width=2, texture=png())]}, "should be 2:1"),
    ("error", structure(nbt=None), "No NBT file"),
    ("error", structure(nbt=file(b"junk", "h.nbt")), "h.nbt is not a structure file"),
    ("error", structure(spacing=8, separation=8), "smaller than spacing"),
    ("error", structure(spacing=5000), "more than 4096"),
    ("error", structure(biomes=["minecraft:plians"]), "Did you mean minecraft:plains?"),
    ("error", structure(biomes=["#minecraft:is_forst"]), "Did you mean #minecraft:is_forest?"),
    ("error", recipe(ingredient="#planx"), "#minecraft:planx does not exist in Minecraft 26.1. Did you mean #minecraft:planks?"),
    ("error", recipe(ingredient="#minecraft:is_forest"), "does not exist"),
    ("error", recipe(ingredient="#p:gems"), "no tags of their own"),
    ("warning", recipe(ingredient="#c:gems"), "only works together with"),
    ("warning", structure(biomes=[]), "never appears"),
    ("warning", {"equipmentSets": [entry("e", **{f"texture{p}": png() for p in ("Helmet", "Chestplate", "Leggings")},
                                         textureHumanoid=png(64, 32), textureHumanoidLeggings=png(64, 32))]},
     "No texture for boots,"),
])
def test_problems(level, project, part):
    [(found_level, message)] = messages(**project)
    assert found_level == level
    assert part in message


def test_what_blocks_the_export():
    assert not check(**recipe(result=""))["canExport"]
    assert check(**recipe(result="stnoe"))["canExport"]  # the game data could be the one that is wrong


@pytest.mark.parametrize("key", ["items", "item_tags"])
def test_incomplete_game_data(key):
    """For example a copy that was downloaded before there were tags in it."""
    project = recipe(ingredient="#nope") if key == "item_tags" else recipe(ingredient="nope")
    result = check({**LISTS, key: []}, **project)
    assert result["problems"] == [] and not result["idsChecked"]


def test_hidden_fields_are_not_checked():
    assert messages(**item(model=file(b"{"))) == []
    assert messages(**recipe(pattern=["nope"] * 9, smithBase="nope")) == []


def test_recipes_that_minecraft_confuses():
    def shaped(id, *pattern):
        return entry(id, pattern=pattern, result="stone")

    gems = {"items": [entry("ruby", texture=png()), entry("opal", texture=png())]}
    left = shaped("a", "p:ruby", "stick", "", "", "", "", "", "", "")
    right = shaped("b", "", "", "", "", "stick", "p:opal", "", "", "")  # mirrored, moved, also flint
    [(level, message)] = messages(recipes=[left, right], **gems)
    assert level == "warning" and 'recipe "A"' in message

    upright = shaped("b", "p:ruby", "", "", "stick", "", "", "", "", "")
    assert messages(recipes=[left, upright], **gems) == []


def test_shared_ids():
    [problem] = check(**item(id="ore"), **block())["problems"]
    assert problem["category"] == "blocks" and "The item with the same ID" in problem["message"]


def test_errors_come_first_and_name_the_entry():
    result = check(items=[entry("a"), entry("b", texture=png())], recipes=recipe(result="")["recipes"])
    assert [(p["level"], p["category"], p["index"]) for p in result["problems"]] == [
        ("error", "recipes", 0), ("warning", "items", 0),
    ]


def test_unexpected_generator_failures_are_reported(monkeypatch):
    monkeypatch.setattr(items, "generate", lambda ctx, entries: 1 / 0)
    result = check(**item())
    assert not result["canExport"]
    assert "ZeroDivisionError" in result["problems"][0]["message"]


def test_route(client, monkeypatch):
    def unavailable(version):
        raise gamedata.GameDataUnavailable

    project = {"name": "P", "namespace": "p"} | {"recipes": [entry("r", type="stonecutting", ingredient="stnoe",
                                                                  result="stick")]}
    monkeypatch.setattr(gamedata, "load", lambda version: LISTS)
    monkeypatch.setattr(gamedata, "load_recipes", unavailable)
    [problem] = client.post("/api/check", json=project).json()["problems"]
    assert problem["level"] == "error"
    monkeypatch.setattr(gamedata, "load", unavailable)
    assert client.post("/api/check", json=project).json() == {
        "problems": [], "canExport": True, "idsChecked": False, "recipesChecked": False}
    assert client.post("/api/check", content=json.dumps({"name": ""})).status_code == 422
