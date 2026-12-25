import json
import shutil
import subprocess
from pathlib import Path

import pytest
from pydantic import ValidationError

from crucible.generators.tools.potion import PotionEffect, PotionInput
from crucible.generators.tools.text import TextInput, TextSegment
from crucible.models import (
    Block, BlockTextures, EquipmentSet, Item, Painting, Project, Recipe, Structure,
)

ENTRY = {"id": "thing", "name": "Thing"}
SIDES = {"top": None, "bottom": None, "north": None, "south": None, "east": None, "west": None}

DEFAULTS = {
    Block: {
        "baseBlock": "", "drop": "", "placeSound": "", "directional": False, "luminance": 0,
        "modelType": "block", "textures": SIDES, "texture": None, "model": None,
    },
    Item: {
        "modelType": "generated", "texture": None, "model": None, "maxStackSize": 64,
        "rarity": "common", "durability": 0, "isFood": False, "nutrition": 4,
        "saturation": 1.2, "canAlwaysEat": False,
    },
    Recipe: {
        "type": "shaped", "result": "", "resultCount": 1, "pattern": [""] * 9,
        "ingredients": [""], "ingredient": "", "experience": 0.1, "cookingTime": 200,
        "smithTemplate": "", "smithBase": "", "smithAddition": "", "smithResult": "",
    },
    Painting: {"author": "", "width": 1, "height": 1, "texture": None},
    Structure: {
        "nbt": None, "step": "surface_structures", "terrainAdaptation": "none", "startHeight": 0,
        "projectedStart": "world_surface", "spacing": 32, "separation": 8, "biomes": [],
    },
    EquipmentSet: {
        "defenseHelmet": 2, "defenseChestplate": 6, "defenseLeggings": 5, "defenseBoots": 2,
        "toughness": 0.0, "knockbackResistance": 0.0, "durability": 250,
        "textureHelmet": None, "textureChestplate": None, "textureLeggings": None,
        "textureBoots": None, "textureHumanoid": None, "textureHumanoidLeggings": None,
        "includeHorseArmor": False, "textureHorseArmorItem": None,
        "textureHorseArmorModel": None, "horseArmorValue": 5,
    },
}
MODELS = pytest.mark.parametrize("model", DEFAULTS, ids=lambda m: m.__name__)


@MODELS
def test_entry_defaults(model):
    assert model(**ENTRY).model_dump() == ENTRY | DEFAULTS[model]


def test_project_defaults():
    assert Project(name="My Pack", namespace="my_pack").model_dump() == {
        "formatVersion": 2, "name": "My Pack", "namespace": "my_pack", "version": "26.1", "author": "",
        "description": "", "blocks": [], "items": [], "recipes": [], "paintings": [],
        "structures": [], "equipmentSets": [],
    }


def test_block_textures_defaults():
    assert BlockTextures().model_dump() == SIDES


def test_tool_defaults():
    assert PotionInput().model_dump() == {
        "potionType": "minecraft:potion", "target": "@s", "count": 1, "useColor": False,
        "colorHex": "#c060ff", "customName": "", "effects": [],
    }
    assert PotionEffect().model_dump() == {
        "id": "minecraft:speed", "duration": 30, "amplifier": 0, "showParticles": True, "ambient": False,
    }
    assert TextInput().model_dump() == {"cmdType": "tellraw", "target": "@s", "segments": []}
    assert TextSegment().model_dump() == {
        "text": "", "color": "white", "hexColor": "#ffffff", "bold": False, "italic": False,
        "underlined": False, "strikethrough": False, "obfuscated": False,
    }


@MODELS
def test_unknown_fields_are_rejected(model):
    with pytest.raises(ValidationError, match="extra_forbidden"):
        model(**ENTRY, surprise=1)


def test_unknown_project_and_nested_fields_are_rejected():
    with pytest.raises(ValidationError, match="extra_forbidden"):
        Project(name="P", namespace="p", surprise=1)
    with pytest.raises(ValidationError, match="extra_forbidden"):
        Block(**ENTRY, textures={"middle": None})


@MODELS
@pytest.mark.parametrize("bad", ["", "Upper", "with space", "dash-ed", "ns:thing", "é", "thing\n"])
def test_invalid_ids_are_rejected(model, bad):
    with pytest.raises(ValidationError):
        model(id=bad, name="Thing")


@MODELS
def test_digits_are_allowed_everywhere_but_blocks(model):
    if model is Block:
        with pytest.raises(ValidationError):
            model(id="ruby_2", name="Ruby")
    else:
        assert model(id="ruby_2", name="Ruby").id == "ruby_2"


@pytest.mark.parametrize("bad", ["", "My_Pack", "my pack"])
def test_invalid_namespaces_are_rejected(bad):
    with pytest.raises(ValidationError):
        Project(name="P", namespace=bad)


@pytest.mark.skipif(shutil.which("node") is None, reason="needs Node.js")
def test_frontend_defaults_match_the_models():
    """The frontend creates new entries itself, so its defaults must be the same contract."""
    module = Path(__file__).parent.parent / "frontend" / "src" / "defaults.js"
    script = (
        f"import * as d from {json.dumps(module.as_uri())};"
        "console.log(JSON.stringify([d.newBlock(), d.newItem(), d.newRecipe(), d.newPainting(),"
        "d.newStructure(), d.newEquipmentSet(), d.newProject()]))"
    )
    out = subprocess.run(
        ["node", "--input-type=module", "-e", script], capture_output=True, text=True, check=True
    )
    *entries, project = json.loads(out.stdout)
    for model, entry in zip(DEFAULTS, entries, strict=True):
        assert entry == {"id": "", "name": ""} | DEFAULTS[model]
    assert project == Project(name="x", namespace="x").model_dump() | {"name": "", "namespace": ""}
