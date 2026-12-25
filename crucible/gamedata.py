"""Vanilla ID lists and recipes: a local folder first, then a download that is kept in that folder."""

import json
import logging
import os
import sys
import tempfile
from collections.abc import Callable
from pathlib import Path

import httpx

from .vanilla_recipes import VanillaRecipes

log = logging.getLogger(__name__)

DEFAULT_URL = "https://joeldadev.github.io/Dripstone/data"
KEYS = (
    "blocks", "items", "biomes", "enchantments", "effects",
    "damage_types", "sound_events", "entities", "game_events", "attributes",
    "block_tags", "item_tags", "biome_tags",  # without their #
)


class GameDataUnavailable(Exception):
    pass


def data_dir() -> Path:
    if custom := os.environ.get("CRUCIBLE_GAMEDATA_DIR"):
        return Path(custom).expanduser()
    if sys.platform == "win32":
        base = os.environ.get("LOCALAPPDATA") or Path.home() / "AppData" / "Local"
    elif sys.platform == "darwin":
        base = Path.home() / "Library" / "Application Support"
    else:
        base = os.environ.get("XDG_DATA_HOME") or Path.home() / ".local" / "share"
    return Path(base) / "crucible" / "gamedata"


def parse(raw: bytes) -> dict[str, list[str]]:
    source = json.loads(raw)
    if not isinstance(source, dict):
        raise ValueError("expected a JSON object")
    result = {}
    for key in KEYS:
        values = source.get(key)
        if not isinstance(values, list):
            values = []
        result[key] = [v if ":" in v else f"minecraft:{v}" for v in values if isinstance(v, str)]
    return result


def parse_recipes(raw: bytes) -> VanillaRecipes:
    try:
        return VanillaRecipes(json.loads(raw))
    except (AttributeError, IndexError, KeyError, TypeError) as exc:
        raise ValueError(f"not a recipe file ({exc!r})") from exc


def load(version: str) -> dict[str, list[str]]:
    return _load(version, f"{version}_data.json", parse)


def load_recipes(version: str) -> VanillaRecipes:
    return _load(version, f"{version}_recipes.json", parse_recipes)


def _load[T](version: str, filename: str, parse: Callable[[bytes], T]) -> T:
    path = data_dir() / filename
    try:
        return parse(path.read_bytes())
    except FileNotFoundError:
        pass
    except (OSError, ValueError) as exc:
        log.warning("Ignoring unreadable game data file %s: %s", path, exc)

    base = os.environ.get("CRUCIBLE_GAMEDATA_URL") or DEFAULT_URL
    url = f"{base.rstrip('/')}/{filename}"
    try:
        response = httpx.get(url, follow_redirects=True, timeout=10)
        response.raise_for_status()
        data = parse(response.content)
    except (httpx.HTTPError, httpx.InvalidURL, ValueError) as exc:
        log.warning("Game data for %s is unavailable: %s", version, exc)
        raise GameDataUnavailable(f"Game data for {version} is unavailable.") from exc

    _save(path, response.content)
    return data


def _save(path: Path, content: bytes) -> None:
    """Failing to keep a copy is not fatal; the data is simply downloaded again next time."""
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=path.parent, suffix=".part", delete=False) as tmp:
            tmp.write(content)
        os.replace(tmp.name, path)
    except OSError as exc:
        log.warning("Could not save game data to %s: %s", path, exc)
