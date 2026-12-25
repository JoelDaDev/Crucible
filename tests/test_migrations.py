import pytest

from crucible import migrations
from crucible.migrations import MIGRATIONS
from crucible.models import FORMAT_VERSION

PROJECT = {"name": "P", "namespace": "p"}


def load(client, **fields):
    return client.post("/api/project/validate", json=PROJECT | fields)


def test_every_older_format_has_a_conversion():
    assert set(MIGRATIONS) == set(range(1, FORMAT_VERSION))


def test_files_without_a_number_load_and_get_one(client):
    body = load(client).json()
    assert body["formatVersion"] == FORMAT_VERSION
    assert next(iter(body)) == "formatVersion"  # first in the file, easy to find


@pytest.mark.parametrize("route", ["/api/project/validate", "/api/check", "/api/export"])
def test_newer_files_are_refused_without_other_errors(client, route):
    response = client.post(route, json=PROJECT | {"formatVersion": FORMAT_VERSION + 1, "unknown": 1})
    assert response.status_code == 422
    [error] = response.json()["errors"]
    assert "newer version of Crucible" in error


@pytest.mark.parametrize("value", [0, -1, "1", 1.5, True, None, [1]])
def test_invalid_numbers(client, value):
    response = load(client, formatVersion=value)
    assert response.status_code == 422
    assert "formatVersion" in response.json()["errors"][0]


@pytest.mark.parametrize("number", [{}, {"formatVersion": 1}])
def test_format_1_is_meat_is_removed(client, number):
    steak = {"id": "steak", "name": "Steak", "isFood": True, "nutrition": 6}
    response = load(client, **number, items=[steak | {"isMeat": True}, {"id": "gem", "name": "Gem"}])
    first, second = response.json()["items"]
    assert "isMeat" not in first and "isMeat" not in second
    assert {key: first[key] for key in steak} == steak


def test_is_meat_is_unknown_in_the_current_format(client):
    response = load(client, formatVersion=FORMAT_VERSION, items=[{"id": "a", "name": "A", "isMeat": True}])
    assert response.json()["errors"] == ['items "A" → isMeat: Unknown field']


@pytest.mark.parametrize("items, expected", [([7], "items #1"), (None, ""), ({"a": 1}, "items")])
def test_damaged_format_1_files(client, items, expected):
    response = load(client, items=items)
    assert response.status_code == 422
    assert expected in response.json()["errors"][0]


@pytest.fixture
def later_version(monkeypatch):
    """Two format changes later: `label` became `title`, then `title` became `name`."""
    def rename(old, new):
        def convert(project):
            for item in project["items"]:
                item[new] = item.pop(old)
        return convert

    monkeypatch.setattr(migrations, "FORMAT_VERSION", 3)
    monkeypatch.setattr(migrations, "MIGRATIONS", {1: rename("label", "title"), 2: rename("title", "name")})


@pytest.mark.parametrize("project, name", [
    ({"items": [{"label": "a"}]}, "a"),
    ({"formatVersion": 1, "items": [{"label": "a"}]}, "a"),
    ({"formatVersion": 2, "items": [{"title": "b"}]}, "b"),
    ({"formatVersion": 3, "items": [{"name": "c"}]}, "c"),
])
def test_conversions_run_in_order_from_the_files_format(later_version, project, name):
    migrations.migrate(project)
    assert project == {"formatVersion": 3, "items": [{"name": name}]}


@pytest.mark.parametrize("project", [{}, {"items": 5}, {"items": [{}]}, {"items": ["x"]}])
def test_damaged_old_files_give_a_message(later_version, project):
    with pytest.raises(migrations.UnsupportedFormat, match="could not be converted from format 1"):
        migrations.migrate(project)
