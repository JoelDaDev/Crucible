import base64
import io
import json
import zipfile

import pytest

from crucible import __version__
from crucible.generators import GENERATORS, blocks, items, pack
from crucible.generators.tools import potion, text
from crucible.models import Asset, BaseModel, Project

EVERY_BYTE = bytes(range(256))


def asset(name):
    return {"filename": name, "data": base64.b64encode(name.encode() + EVERY_BYTE).decode()}


def full_project():
    entry = {"id": "thing", "name": "Thing"}
    sides = ["top", "bottom", "north", "south", "east", "west"]
    equipment = [
        "textureHelmet", "textureChestplate", "textureLeggings", "textureBoots", "textureHumanoid",
        "textureHumanoidLeggings", "textureHorseArmorItem", "textureHorseArmorModel",
    ]
    return {
        "name": "Full",
        "namespace": "full",
        "blocks": [entry | {
            "textures": {side: asset(f"{side}.png") for side in sides},
            "texture": asset("block.png"), "model": asset("block.json"),
        }],
        "items": [entry | {"texture": asset("item.png"), "model": asset("item.json")}],
        "recipes": [entry],
        "paintings": [entry | {"texture": asset("painting.png")}],
        "structures": [entry | {"nbt": asset("house.nbt")}],
        "equipmentSets": [entry | {key: asset(f"{key}.png") for key in equipment}],
    }


def collect_assets(value):
    if isinstance(value, Asset):
        return [value]
    if isinstance(value, BaseModel):
        return [a for name in type(value).model_fields for a in collect_assets(getattr(value, name))]
    if isinstance(value, list):
        return [a for child in value for a in collect_assets(child)]
    return []


def unwritten(*_):
    raise NotImplementedError


@pytest.fixture
def stubs(monkeypatch):
    """Turn every generator back into an unwritten one."""
    for _, module in GENERATORS:
        monkeypatch.setattr(module, "generate", unwritten)


def unzip(file):
    with zipfile.ZipFile(io.BytesIO(base64.b64decode(file["data"]))) as zf:
        return {name: zf.read(name) for name in zf.namelist()}


def test_version(client):
    assert client.get("/api/version").json() == {"version": __version__}


# --- validate


def test_assets_survive_save_validate_load(client):
    first = client.post("/api/project/validate", json=full_project())
    assert first.status_code == 200
    saved = json.dumps(first.json(), indent=2)
    second = client.post("/api/project/validate", content=saved)
    assert second.json() == first.json()

    assets = collect_assets(Project.model_validate(second.json()))
    assert len(assets) == 6 + 2 + 2 + 1 + 1 + 8  # every asset field in the contract
    for item in assets:
        assert item.data == item.filename.encode() + EVERY_BYTE


def test_validate_fills_defaults(client):
    body = client.post("/api/project/validate", json={"name": "P", "namespace": "p", "items": [
        {"id": "a", "name": "A"}]}).json()
    assert body["version"] == "26.1"
    assert body["items"][0]["maxStackSize"] == 64
    assert body["equipmentSets"] == []


@pytest.mark.parametrize("change, expected", [
    ({"blocks": [{"id": "ore", "name": "Ruby Ore", "luminance": 99}]}, ['blocks "Ruby Ore"', "luminance", "15"]),
    ({"blocks": [{"id": "ore2", "name": "Ruby Ore"}]}, ['blocks "Ruby Ore"', "id", "lowercase"]),
    ({"items": [{"name": "Gem"}]}, ['items "Gem"', "id", "required"]),
    ({"items": [{"id": "gem", "name": "Gem", "colour": 1}]}, ['items "Gem"', "colour", "Unknown"]),
    ({"items": [{"id": "gem", "name": "Gem", "texture": {"filename": "a.png", "data": "?"}}]},
     ['items "Gem"', "texture", "base64"]),
    ({"items": [{"id": "gem", "name": "A"}, {"id": "gem", "name": "B"}]}, ['items "B"', "id", "more than once"]),
    ({"recipes": [7]}, ["recipes #1", "object"]),
    ({"version": "1.0"}, ["version"]),
])
def test_validate_errors_name_entry_and_field(client, change, expected):
    response = client.post("/api/project/validate", json={"name": "P", "namespace": "p"} | change)
    assert response.status_code == 422
    [error] = response.json()["errors"]
    for part in expected:
        assert part in error


@pytest.mark.parametrize("body", [
    "", "nope", "[]", "null", b"\xff\xfe\x00", '{"name": NaN}',
    '{"name":"P","namespace":"p","items":[{"id":"a","name":"A","saturation":1e999}]}',
])
def test_validate_rejects_garbage(client, body):
    response = client.post("/api/project/validate", content=body)
    assert response.status_code == 422
    assert response.json()["errors"]


# --- export


def test_export_with_all_stubs(client, stubs):
    assert client.post("/api/export", json=full_project()).json() == {
        "files": [],
        "skipped": ["pack", "blocks", "items", "recipes", "paintings", "structures", "equipmentSets"],
    }


def test_export_only_runs_categories_with_entries(client, stubs):
    body = client.post("/api/export", json={"name": "P", "namespace": "p"}).json()
    assert body == {"files": [], "skipped": ["pack"]}


def test_export_with_fake_generators(client, stubs, monkeypatch):
    def fake_pack(ctx):
        ctx.data.write_json("fake.json", {"formats": [ctx.data_format, ctx.resource_format]})
        ctx.data.append_line("shared.txt", "pack")

    def fake_blocks(ctx, entries):
        ctx.data.append_line("shared.txt", "blocks")
        for block in entries:
            ctx.resources.write_bytes(f"{ctx.namespace}/{block.id}.bin", block.textures.top.data)

    def half_written(ctx, entries):
        ctx.data.append_line("shared.txt", "discard me")
        ctx.resources.write_text("discarded.txt", "x")
        raise NotImplementedError

    monkeypatch.setattr(pack, "generate", fake_pack)
    monkeypatch.setattr(blocks, "generate", fake_blocks)
    monkeypatch.setattr(items, "generate", half_written)

    body = client.post("/api/export", json=full_project()).json()
    assert body["skipped"] == ["items", "recipes", "paintings", "structures", "equipmentSets"]
    data, resources = body["files"]
    assert data["filename"] == "full_datapack.zip"
    assert resources["filename"] == "full_resourcepack.zip"
    files = unzip(data)
    assert json.loads(files.pop("fake.json")) == {"formats": [[101, 1], [84, 0]]}
    assert files == {"shared.txt": b"pack\nblocks\n"}
    assert unzip(resources) == {"full/thing.bin": b"top.png" + EVERY_BYTE}


def test_export_leaves_out_an_empty_pack(client, monkeypatch):
    monkeypatch.setattr(pack, "generate", lambda ctx: ctx.resources.write_text("a.txt", "a"))
    body = client.post("/api/export", json={"name": "P", "namespace": "p"}).json()
    assert [f["filename"] for f in body["files"]] == ["p_resourcepack.zip"]
    assert body["skipped"] == []


def test_export_reports_the_failing_generator(client, monkeypatch, caplog):
    def broken(ctx, entries):
        raise ValueError("no texture on top")

    monkeypatch.setattr(blocks, "generate", broken)
    response = client.post("/api/export", json=full_project())
    assert response.status_code == 500
    body = response.json()
    assert body["generator"] == "blocks"
    assert "blocks" in body["detail"] and "no texture on top" in body["detail"]
    assert "Traceback" in caplog.text


# --- tools


@pytest.mark.parametrize("name, module", [("potion", potion), ("text", text)])
def test_tools(client, monkeypatch, name, module):
    url = f"/api/tools/{name}"
    monkeypatch.setattr(module, "generate", unwritten)
    assert client.post(url, json={}).status_code == 501

    monkeypatch.setattr(module, "generate", lambda data: f"for {data.target}")
    assert client.post(url, json={"target": "@a"}).json() == {"command": "for @a"}

    def broken(data):
        raise KeyError("oops")

    monkeypatch.setattr(module, "generate", broken)
    response = client.post(url, json={})
    assert response.status_code == 500
    assert name in response.json()["detail"] and "oops" in response.json()["detail"]


def test_tool_validation(client):
    response = client.post("/api/tools/potion", json={"effects": [{"duration": 0}]})
    assert response.status_code == 422
    assert response.json()["errors"][0].startswith("effects #1 → duration")


# --- routing


def test_unknown_api_routes_are_not_the_spa(client):
    assert client.get("/api/nope").status_code == 404


def test_spa_fallback(client, monkeypatch, tmp_path):
    static = tmp_path / "static"
    (static / "assets").mkdir(parents=True)
    (tmp_path / "secret.txt").write_text("secret")
    (static / "index.html").write_text("index")
    (static / "assets" / "app.js").write_text("js")
    monkeypatch.setattr("crucible.app.STATIC_DIR", static)

    assert client.get("/").text == "index"
    assert client.get("/tools/potion").text == "index"
    assert client.get("/%2e%2e/secret.txt").text == "index"
    script = client.get("/assets/app.js")
    assert script.text == "js" and script.headers["content-type"].startswith("text/javascript")
    assert client.get("/assets/gone.js").status_code == 404
