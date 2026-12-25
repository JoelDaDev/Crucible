"""The real generators. Formats were checked against Minecraft itself; these guard the logic."""

import json
from typing import get_args

import pytest

from crucible.exporter import ExportError, export_project
from crucible.generators import GENERATORS
from crucible.generators.base import PACK_FORMATS, PackContext
from crucible.generators.tools import potion, text
from crucible.models import Project

PNG = {"filename": "Some Texture.png", "data": b"png"}


def entry(id, **fields):
    return {"id": id, "name": id.title(), **fields}


def generate(**lists):
    """Run every generator like an export does and return the context."""
    ctx = PackContext(Project(name="Pack", namespace="my_pack", **lists))
    for key, module in GENERATORS:
        if key == "pack":
            module.generate(ctx)
        elif entries := getattr(ctx.project, key):
            module.generate(ctx, entries)
    return ctx


def read(writer, path):
    return json.loads(writer.files[path])


def recipe(**fields):
    project = {"items": [entry("ruby")], "blocks": [entry("ore")], "equipmentSets": [entry("gem")]}
    ctx = generate(recipes=[entry("r", **fields)], **project)
    return read(ctx.data, "data/my_pack/recipe/r.json")


def everything():
    return generate(
        blocks=[
            entry("ore", textures={"top": PNG, "north": PNG}, luminance=5, directional=True),
            entry("lamp", modelType="custom", texture=PNG,
                  model={"filename": "m.json", "data": b'{"textures": {"0": "abc", "1": "#0"}}'}),
            entry("bare"),
        ],
        items=[entry("ore", texture=PNG), entry("tool", modelType="handheld", texture=PNG), entry("bare")],
        paintings=[entry("sea", texture=PNG)],
        structures=[entry("hut", nbt={"filename": "x.nbt", "data": b"nbt"})],
        equipmentSets=[entry("gem", includeHorseArmor=True, **{key: PNG for key in (
            "textureHelmet", "textureChestplate", "textureLeggings", "textureBoots", "textureHumanoid",
            "textureHumanoidLeggings", "textureHorseArmorItem", "textureHorseArmorModel")})],
        recipes=[entry("ore", type="stonecutting", ingredient="stone", result="my_pack:ore")],
    )


def test_an_empty_project_exports_both_packs():
    body = export_project(Project(name="Pack", namespace="my_pack"))
    assert [f["filename"] for f in body["files"]] == ["my_pack_datapack.zip", "my_pack_resourcepack.zip"]
    assert body["skipped"] == []


def test_all_references_between_files_exist():
    ctx = everything()
    data, resources = ctx.data.files, ctx.resources.files

    for path in [p for p in data if p.endswith(".mcfunction")]:
        for line in data[path].decode().splitlines():
            words = line.split()
            for word, target in zip(words, words[1:]):
                if word == "function":
                    assert f"data/my_pack/function/{target.removeprefix('my_pack:')}.mcfunction" in data
                if word == "loot" and target.startswith("my_pack:"):
                    assert f"data/my_pack/loot_table/{target.removeprefix('my_pack:')}.json" in data

    own_models = {
        value for content in data.values() if b"item_model" in content
        for value in content.decode().replace("\\", "").split('"') if value.startswith("my_pack:")
        and f"assets/my_pack/items/{value.removeprefix('my_pack:')}.json" in resources
    }
    definitions = {p for p in resources if p.startswith("assets/my_pack/items/")}
    assert len(own_models) == len(definitions) == 9  # none is unused
    for path in definitions:
        model = read(ctx.resources, path)["model"]["model"].removeprefix("my_pack:")
        for texture in read(ctx.resources, f"assets/my_pack/models/{model}.json")["textures"].values():
            if not texture.startswith("#"):
                assert f"assets/my_pack/textures/{texture.removeprefix('my_pack:')}.png" in resources
    for layer, [part] in read(ctx.resources, "assets/my_pack/equipment/gem.json")["layers"].items():
        assert part["texture"] == "my_pack:gem"
        assert f"assets/my_pack/textures/entity/equipment/{layer}/gem.png" in resources


def test_entries_without_files_keep_a_vanilla_look():
    ctx = generate(items=[entry("a")], blocks=[entry("b", baseBlock="oak_log[axis=x]")], equipmentSets=[entry("c")])
    assert list(ctx.resources.files) == ["pack.mcmeta"]
    block = ctx.data.files["data/my_pack/loot_table/give/blocks/b.json"]
    assert b'"minecraft:item_model": "minecraft:oak_log"' in block


def test_item_components():
    def components(**fields):
        ctx = generate(items=[entry("a", **fields)])
        table = read(ctx.data, "data/my_pack/loot_table/give/items/a.json")
        [item] = table["pools"][0]["entries"]
        assert item["name"] == "minecraft:flint"
        return item["functions"][0]["components"]

    plain = components(maxStackSize=16)
    assert plain["minecraft:max_stack_size"] == 16
    assert "minecraft:food" not in plain and "minecraft:max_damage" not in plain
    tool = components(durability=100)
    assert (tool["minecraft:max_stack_size"], tool["minecraft:max_damage"]) == (1, 100)
    food = components(isFood=True, nutrition=3, saturation=2.5)
    assert food["minecraft:food"] == {"nutrition": 3, "saturation": 2.5, "can_always_eat": False}


@pytest.mark.parametrize("version, data_format, resource_format, new", [
    ("26.1", [101, 1], [84, 0], False),
    ("26.2", [107, 1], [88, 0], False),
    ("26.3", [121, 0], [97, 1], True),
    ("26.4", [129, 0], [104, 0], True),
])
def test_formats_per_version(version, data_format, resource_format, new):
    ctx = generate(version=version, items=[entry("a")], blocks=[entry("b")])
    assert read(ctx.data, "pack.mcmeta")["pack"]["min_format"] == data_format
    assert read(ctx.resources, "pack.mcmeta")["pack"]["max_format"] == resource_format

    placed = read(ctx.data, "data/my_pack/advancement/placed_block.json")["criteria"]["placed"]
    condition = placed["conditions"]["location"]
    for path in ("give/items/a", "give/blocks/b", "blocks/b"):
        [item] = read(ctx.data, f"data/my_pack/loot_table/{path}.json")["pools"][0]["entries"]
        if new:
            assert "functions" not in item
            assert item["modifier"]["type"] == "minecraft:set_components"
            assert item["modifier"]["components"]["minecraft:item_name"]
        else:
            assert "modifier" not in item
            assert item["functions"][0]["function"] == "minecraft:set_components"
    assert condition["type"] == "minecraft:match_tool" if new else condition[0]["condition"] == "minecraft:match_tool"


def test_every_version_has_formats():
    assert list(PACK_FORMATS) == list(get_args(Project.model_fields["version"].annotation))


def test_names_survive_quotes():
    ctx = generate(items=[{"id": "a", "name": "Joel's \"Gem\""}])
    [item] = read(ctx.data, "data/my_pack/loot_table/give/items/a.json")["pools"][0]["entries"]
    assert item["functions"][0]["components"]["minecraft:item_name"] == {"text": "Joel's \"Gem\""}


def test_armor_durability_and_modifiers():
    ctx = generate(equipmentSets=[entry("gem", durability=160)])
    found = {}
    for piece in ("helmet", "chestplate", "leggings", "boots"):
        table = read(ctx.data, f"data/my_pack/loot_table/give/equipment/gem_{piece}.json")
        parts = table["pools"][0]["entries"][0]["functions"][0]["components"]
        found[piece] = parts["minecraft:max_damage"]
        assert {m["id"] for m in parts["minecraft:attribute_modifiers"]} == {f"minecraft:armor.{piece}"}
    assert found == {"helmet": 110, "chestplate": 160, "leggings": 150, "boots": 130}


def test_shaped_recipe_is_trimmed():
    body = recipe(pattern=["", "", "", "", "stone", "my_pack:ruby", "", "stone", ""], result="stick", resultCount=4)
    assert body["pattern"] == ["AB", "A "]
    assert body["key"] == {"A": "minecraft:stone", "B": "minecraft:flint"}
    assert body["result"] == {"id": "minecraft:stick", "count": 4}


def test_shapeless_recipe_skips_empty_rows():
    body = recipe(type="shapeless", ingredients=["", "#planks", "my_pack:ore"], result="my_pack:gem_boots")
    assert body["ingredients"] == ["#minecraft:planks", "minecraft:item_frame"]
    assert body["result"]["id"] == "minecraft:diamond_boots"


@pytest.mark.parametrize("fields, message", [
    ({"result": "stone"}, "empty pattern"),
    ({"type": "stonecutting", "ingredient": "stone"}, "no result"),
    ({"type": "smelting", "result": "stone"}, "no ingredient"),
    ({"type": "smithing_transform", "smithResult": "stone"}, "no base"),
    ({"type": "shapeless", "result": "stone"}, "1 to 9 ingredients"),
    ({"type": "stonecutting", "ingredient": "stone", "result": "my_pack:nope"}, "not in this project"),
    ({"type": "stonecutting", "ingredient": "stone", "result": "my_pack:gem_boots", "resultCount": 2}, "stacks to 1"),
])
def test_incomplete_recipes_explain_themselves(fields, message):
    with pytest.raises(ValueError, match=message) as error:
        recipe(**fields)
    assert 'Recipe "R"' in str(error.value)


@pytest.mark.parametrize("fields, message", [
    ({}, "no NBT file"),
    ({"nbt": {"filename": "x.nbt", "data": b""}, "spacing": 8, "separation": 8}, "smaller than spacing"),
])
def test_incomplete_structures_explain_themselves(fields, message):
    with pytest.raises(ExportError, match=message):
        export_project(Project(name="P", namespace="p", structures=[entry("s", **fields)]))


def test_potion_command():
    assert potion.generate(potion.PotionInput()) == "/give @s minecraft:potion 1"
    command = potion.generate(potion.PotionInput(
        potionType="minecraft:tipped_arrow", target="@a", count=3, useColor=True, colorHex="#0000ff",
        customName="Joel's", effects=[potion.PotionEffect(id="speed", duration=60, amplifier=1)],
    ))
    assert command == (
        '/give @a minecraft:tipped_arrow[potion_contents={"custom_color":255,"custom_effects":[{"id":'
        '"minecraft:speed","duration":1200,"amplifier":1,"ambient":false,"show_particles":true}]},'
        'potion_duration_scale=1.0,custom_name={"text":"Joel\'s","italic":false}] 3'
    )


def test_text_command():
    hello = text.TextSegment(text="Hi ", color="gold", bold=True)
    hexed = text.TextSegment(text="you", color="__hex__", hexColor="#12ab34")
    assert text.generate(text.TextInput(segments=[hello])) == '/tellraw @s {"text":"Hi ","color":"gold","bold":true}'
    assert text.generate(text.TextInput(cmdType="actionbar", target="@a", segments=[hello, hexed])) == (
        '/title @a actionbar ["",{"text":"Hi ","color":"gold","bold":true},{"text":"you","color":"#12ab34"}]'
    )
