"""The FastAPI app: API routes, the built frontend, and the SPA fallback."""

import json
import logging
import math
import mimetypes
from pathlib import Path
from typing import get_args

from fastapi import FastAPI, HTTPException, Request
from fastapi.concurrency import run_in_threadpool
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse, PlainTextResponse, Response
from pydantic import ValidationError

from . import __version__, gamedata
from .checks import check_project
from .exporter import ExportError, describe_exception, export_project
from .generators import GENERATORS
from .generators.tools import potion, text
from .migrations import UnsupportedFormat, migrate
from .models import Project

log = logging.getLogger(__name__)

STATIC_DIR = Path(__file__).parent / "static"
VERSIONS = get_args(Project.model_fields["version"].annotation)

# Windows can have these mapped to text/plain in the registry, which breaks ES modules.
mimetypes.add_type("text/javascript", ".js")
mimetypes.add_type("text/css", ".css")

app = FastAPI(title="Crucible", version=__version__, docs_url=None, redoc_url=None, openapi_url=None)


# --- Readable validation errors ---------------------------------------------------------


class InvalidProject(Exception):
    def __init__(self, errors: list[str]) -> None:
        super().__init__("; ".join(errors))
        self.errors = errors


def describe_error(error: dict, raw) -> str:
    """Turn a Pydantic error into e.g. `blocks "Ruby Ore" → luminance: Input should be ...`."""
    where: list[str] = []
    value = raw
    for part in error["loc"]:
        try:
            value = value[part]
        except (KeyError, IndexError, TypeError):
            value = None
        if isinstance(part, int):
            entry = value if isinstance(value, dict) else {}
            name = entry.get("name") or entry.get("id")
            label = f'"{name}"' if isinstance(name, str) else f"#{part + 1}"
            where[-1:] = [f"{where[-1]} {label}" if where else label]
        else:
            where.append(str(part))

    kind = error["type"]
    if kind == "missing":
        message = "This field is required"
    elif kind == "extra_forbidden":
        message = "Unknown field"
    elif kind == "string_pattern_mismatch" and "#" not in error["ctx"]["pattern"]:
        digits = ", digits" if "0-9" in error["ctx"]["pattern"] else ""
        message = f"Only lowercase letters{digits} and underscores are allowed"
    elif kind in ("model_type", "model_attributes_type", "dict_type"):
        message = "Expected a JSON object"
    else:
        message = error["msg"].removeprefix("Value error, ")
    return f"{' → '.join(where)}: {message}" if where else message


def _finite(number: str) -> float:
    value = float(number)
    if not math.isfinite(value):
        raise ValueError(f"{number} is not an allowed number")
    return value


def parse_project(body: bytes) -> Project:
    try:
        raw = json.loads(body, parse_constant=_finite, parse_float=_finite)
    except json.JSONDecodeError as exc:
        raise InvalidProject([f"Not valid JSON: {exc.msg} (line {exc.lineno}, column {exc.colno})"]) from exc
    except (ValueError, RecursionError) as exc:
        raise InvalidProject([f"Not valid JSON: {exc}"]) from exc

    if isinstance(raw, dict):
        try:
            migrate(raw)
        except UnsupportedFormat as exc:
            raise InvalidProject([str(exc)]) from exc

    try:
        project = Project.model_validate(raw)
    except ValidationError as exc:
        raise InvalidProject([describe_error(e, raw) for e in exc.errors()]) from exc

    errors = []
    for key, _ in GENERATORS:
        seen = set()
        for entry in getattr(project, key, []):
            if entry.id in seen:
                errors.append(f'{key} "{entry.name}" → id: "{entry.id}" is used more than once')
            seen.add(entry.id)
    if errors:
        raise InvalidProject(errors)
    return project


def _invalid(errors: list[str]) -> JSONResponse:
    return JSONResponse({"detail": "; ".join(errors), "errors": errors}, status_code=422)


@app.exception_handler(InvalidProject)
async def invalid_project(_: Request, exc: InvalidProject):
    return _invalid(exc.errors)


@app.exception_handler(RequestValidationError)
async def invalid_request(_: Request, exc: RequestValidationError):
    return _invalid([
        describe_error({**e, "loc": e["loc"][1:]}, exc.body) for e in exc.errors()
    ])


# --- API ----------------------------------------------------------------------------------


@app.get("/api/version")
def version():
    return {"version": __version__}


@app.get("/api/gamedata/{version}")
def game_data(version: str):
    if version not in VERSIONS:
        raise HTTPException(404, f"Unknown pack version: {version}")
    try:
        return gamedata.load(version)
    except gamedata.GameDataUnavailable as exc:
        raise HTTPException(503, str(exc)) from exc


@app.post("/api/project/validate")
async def validate_project(request: Request):
    project = await run_in_threadpool(parse_project, await request.body())
    return Response(project.model_dump_json(), media_type="application/json")


def _check(body: bytes) -> dict:
    project = parse_project(body)
    try:
        lists = gamedata.load(project.version)
    except gamedata.GameDataUnavailable:
        return check_project(project, None)
    try:
        recipes = gamedata.load_recipes(project.version)
    except gamedata.GameDataUnavailable:
        recipes = None
    return check_project(project, lists, recipes)


@app.post("/api/check")
async def check(request: Request):
    """Problems to show before exporting. Vanilla IDs and recipes are only checked if there is game data."""
    return await run_in_threadpool(_check, await request.body())


@app.post("/api/export")
async def export(request: Request):
    body = await request.body()
    try:
        return await run_in_threadpool(lambda: export_project(parse_project(body)))
    except ExportError as exc:
        return JSONResponse(
            {"detail": str(exc), "generator": exc.generator, "message": exc.message}, status_code=500
        )


def _run_tool(name: str, module, data) -> dict:
    try:
        return {"command": module.generate(data)}
    except NotImplementedError:
        raise HTTPException(501, "Generator not written yet") from None
    except Exception as exc:
        log.exception("Tool generator %r failed", name)
        raise HTTPException(500, f'The "{name}" generator failed: {describe_exception(exc)}') from exc


@app.post("/api/tools/potion")
def potion_command(data: potion.PotionInput):
    return _run_tool("potion", potion, data)


@app.post("/api/tools/text")
def text_command(data: text.TextInput):
    return _run_tool("text", text, data)


# --- Frontend -----------------------------------------------------------------------------


@app.get("/{path:path}", include_in_schema=False)
def frontend(path: str):
    if path == "api" or path.startswith("api/"):
        raise HTTPException(404, "Not found")

    root = STATIC_DIR.resolve()
    index = root / "index.html"
    if not index.is_file():
        return PlainTextResponse(
            "The frontend has not been built. Run `npm install` and `npm run build` in frontend/.",
            status_code=503,
        )
    try:
        file = (root / path).resolve()
        if file != index and file.is_relative_to(root) and file.is_file():
            return FileResponse(file)
    except (OSError, ValueError):  # e.g. a null byte or an over-long name
        pass
    if path.startswith("assets/"):
        raise HTTPException(404, "Not found")
    return FileResponse(index, headers={"Cache-Control": "no-cache"})
