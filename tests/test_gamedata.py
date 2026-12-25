import json

import httpx
import pytest

from crucible import gamedata

SOURCE = {"blocks": ["alpha", "minecraft:beta", "other:gamma"], "extra": [1]}
EXPECTED = {key: [] for key in gamedata.KEYS} | {
    "blocks": ["minecraft:alpha", "minecraft:beta", "other:gamma"],
}


class FakeNetwork:
    def __init__(self):
        self.calls = []
        self.reply = httpx.Response(404)

    def get(self, url, **_):
        self.calls.append(url)
        if isinstance(self.reply, Exception):
            raise self.reply
        self.reply.request = httpx.Request("GET", url)
        return self.reply


@pytest.fixture
def folder(monkeypatch, tmp_path):
    monkeypatch.setenv("CRUCIBLE_GAMEDATA_DIR", str(tmp_path / "data"))
    return tmp_path / "data"


@pytest.fixture
def network(monkeypatch, folder):
    fake = FakeNetwork()
    monkeypatch.setenv("CRUCIBLE_GAMEDATA_URL", "https://example.test/base/")
    monkeypatch.setattr(gamedata.httpx, "get", fake.get)
    return fake


def test_local_file_is_used_first(client, network, folder):
    folder.mkdir()
    (folder / "26.1_data.json").write_text(json.dumps(SOURCE))
    assert client.get("/api/gamedata/26.1").json() == EXPECTED
    assert network.calls == []


def test_download_is_saved(client, network, folder):
    network.reply = httpx.Response(200, json=SOURCE)
    assert client.get("/api/gamedata/26.2").json() == EXPECTED
    assert client.get("/api/gamedata/26.2").json() == EXPECTED
    assert network.calls == ["https://example.test/base/26.2_data.json"]
    assert [p.name for p in folder.iterdir()] == ["26.2_data.json"]


def test_damaged_local_file_is_downloaded_again(client, network, folder):
    folder.mkdir()
    (folder / "26.1_data.json").write_text("{")
    network.reply = httpx.Response(200, json=SOURCE)
    assert client.get("/api/gamedata/26.1").json() == EXPECTED
    assert json.loads((folder / "26.1_data.json").read_text()) == SOURCE


@pytest.mark.parametrize("reply", [
    httpx.Response(404),
    httpx.Response(200, text="<html>not data</html>"),
    httpx.ConnectError("no network"),
], ids=["missing", "not-json", "offline"])
def test_unavailable(client, network, folder, reply):
    network.reply = reply
    response = client.get("/api/gamedata/26.1")
    assert response.status_code == 503
    assert "unavailable" in response.json()["detail"]
    assert not folder.exists()


def test_unknown_version(client, network):
    assert client.get("/api/gamedata/1.0").status_code == 404
    assert network.calls == []
