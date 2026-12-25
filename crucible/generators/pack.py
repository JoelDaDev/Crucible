from .base import PackContext
from .common import HEADER, compact, data_path


def generate(ctx: PackContext) -> None:
    """Write pack.mcmeta for both packs and the tick and load functions.

    Runs first, on every export. Other generators add to the functions with
    `ctx.data.append_line(data_path(ctx, "function", "tick", "mcfunction"), line)`.
    """
    for writer, pack_format in ((ctx.data, ctx.data_format), (ctx.resources, ctx.resource_format)):
        writer.write_json("pack.mcmeta", {
            "pack": {
                "description": ctx.project.description or ctx.project.name,
                "min_format": list(pack_format),
                "max_format": list(pack_format),
            },
        })

    for name in ("tick", "load"):
        ctx.data.append_line(data_path(ctx, "function", name, "mcfunction"), HEADER)
        ctx.data.write_json(f"data/minecraft/tags/function/{name}.json", {"values": [f"{ctx.namespace}:{name}"]})

    message = {"text": f"[Crucible] {ctx.project.name} loaded", "color": "gold"}
    ctx.data.append_line(data_path(ctx, "function", "load", "mcfunction"), f"tellraw @a {compact(message)}")
