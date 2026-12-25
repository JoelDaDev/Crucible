"""frontend/src/references.js: updating the uses of an ID that was renamed."""

import json
import shutil
import subprocess
from pathlib import Path

import pytest

from crucible.models import Block, Recipe

pytestmark = pytest.mark.skipif(shutil.which("node") is None, reason="needs Node.js")
MODULE = Path(__file__).parent.parent / "frontend" / "src" / "references.js"


def run(expression, blocks=(), items=(), sets=(), recipes=(), namespace="my"):
    """Run a rename on a project and return its blocks' drops and its recipes."""
    project = {
        "namespace": namespace, "items": [{"id": i} for i in items],
        "blocks": [{"id": i, "drop": drop} for i, drop in dict(blocks).items()],
        "equipmentSets": [{"id": i, "includeHorseArmor": horse} for i, horse in dict(sets).items()],
        "recipes": list(recipes),
    }
    script = (
        f"import * as r from {json.dumps(MODULE.as_uri())}; const p = {json.dumps(project)};"
        f"r.renameInProject(p, {expression}); console.log(JSON.stringify(p))"
    )
    out = subprocess.run(["node", "--input-type=module", "-e", script], capture_output=True, text=True, check=True)
    result = json.loads(out.stdout)
    return {block["id"]: block["drop"] for block in result["blocks"]}, result["recipes"]


def test_every_field_that_takes_an_own_id_is_updated():
    recipe = Recipe(id="r", name="R").model_dump()
    refs = [k for k in recipe if k in ("ingredient", "result") or k.startswith("smith")]
    recipe |= dict.fromkeys(refs, "my:ruby") | {"pattern": ["my:ruby", ""] * 4 + ["my:ruby"],
                                                "ingredients": ["my:ruby", "minecraft:stick"]}
    assert "drop" in Block.model_fields and len(refs) == 6
    drops, [after] = run("r.entryRename(p, p.items[0], 'gem')", {"ore": "my:ruby"}, ["ruby"], recipes=[recipe])
    assert drops == {"ore": "my:gem"}
    assert after == json.loads(json.dumps(recipe).replace("my:ruby", "my:gem"))


def test_only_exact_uses_are_updated():
    drops = {"a": "my:ruby_ore", "b": "other:ruby", "c": "minecraft:ruby", "d": "ruby", "e": "#my:ruby", "f": "",
             "g": " my:ruby "}
    after, _ = run("r.entryRename(p, p.items[0], 'gem')", drops, ["ruby"])
    assert after == drops | {"g": "my:gem"}


def test_armor_pieces_follow_their_set():
    drops = {"a": "my:ruby_helmet", "b": "my:ruby_horse_armor", "c": "my:ruby", "d": "my:topaz_boots"}
    after, _ = run("r.entryRename(p, p.equipmentSets[0], 'gem')", drops, sets={"ruby": True, "topaz": False})
    assert after == drops | {"a": "my:gem_helmet", "b": "my:gem_horse_armor"}


def test_with_a_shared_id_only_the_one_in_use_counts():
    drops = {"ruby": "my:ruby"}  # the item, see `resolve` in common.py
    assert run("r.entryRename(p, p.blocks[0], 'gem')", drops, ["ruby"])[0] == drops
    assert run("r.entryRename(p, p.items[0], 'gem')", drops, ["ruby"])[0] == {"ruby": "my:gem"}


@pytest.mark.parametrize("before, after, expected", [
    ("my", "new", {"a": "new:ruby", "b": "new:typo", "c": "minecraft:stone", "d": "stone", "e": "myother:x"}),
    ("minecraft", "new", {"a": "my:ruby", "b": "my:typo", "c": "new:stone", "d": "new:stone", "e": "myother:x"}),
])
def test_namespace(before, after, expected):
    drops = {"a": "my:ruby", "b": "my:typo", "c": "minecraft:stone", "d": "stone", "e": "myother:x"}
    result, _ = run(f"r.namespaceRename(p, '{before}', '{after}')", drops, ["ruby", "stone"], namespace=before)
    assert result == expected
