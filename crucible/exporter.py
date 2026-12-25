"""Runs the generators and builds the zips."""

import base64
import logging

from .generators import GENERATORS
from .generators.base import PackContext
from .models import Project

log = logging.getLogger(__name__)


class ExportError(Exception):
    def __init__(self, generator: str, message: str) -> None:
        super().__init__(f'The "{generator}" generator failed: {message}')
        self.generator = generator
        self.message = message


def describe_exception(exc: Exception) -> str:
    return f"{type(exc).__name__}: {exc}" if str(exc) else type(exc).__name__


def run_generators(ctx: PackContext) -> list[str]:
    """Fill the context's packs. Returns the generators that are not written yet."""
    skipped = []
    for key, module in GENERATORS:
        args = []
        if key != "pack":
            entries = getattr(ctx.project, key)
            if not entries:
                continue
            args.append(entries)

        before = dict(ctx.data.files), dict(ctx.resources.files)
        try:
            module.generate(ctx, *args)
        except NotImplementedError:
            ctx.data.files, ctx.resources.files = before
            skipped.append(key)
        except Exception as exc:
            raise ExportError(key, describe_exception(exc)) from exc
    return skipped


def export_project(project: Project) -> dict:
    ctx = PackContext(project)
    try:
        skipped = run_generators(ctx)
    except ExportError as exc:
        log.exception("Generator %r failed", exc.generator)
        raise

    files = [
        {
            "filename": f"{project.namespace}_{suffix}.zip",
            "data": base64.b64encode(writer.to_zip()).decode("ascii"),
        }
        for suffix, writer in (("datapack", ctx.data), ("resourcepack", ctx.resources))
        if writer.files
    ]
    return {"files": files, "skipped": skipped}
