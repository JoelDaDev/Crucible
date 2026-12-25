from ..models import Painting
from .base import PackContext
from .common import data_path, write_give_function, write_texture


def generate(ctx: PackContext, paintings: list[Painting]) -> None:
    """Write the painting variants, their textures and the give_paintings function."""
    ids = {painting.id: f"{ctx.namespace}:{painting.id}" for painting in paintings}

    for painting in paintings:
        variant = {
            "asset_id": ids[painting.id],
            "width": painting.width,
            "height": painting.height,
            "title": {"text": painting.name, "color": "yellow"},
        }
        if painting.author:
            variant["author"] = {"text": painting.author, "color": "gray"}
        ctx.data.write_json(data_path(ctx, "painting_variant", painting.id), variant)
        if painting.texture:
            write_texture(ctx, f"painting/{painting.id}", painting.texture)

    # Lets ordinary paintings turn into these at random, like the vanilla ones.
    ctx.data.write_json("data/minecraft/tags/painting_variant/placeable.json", {"values": list(ids.values())})
    write_give_function(ctx, "paintings", {
        name: {"id": "minecraft:painting", "components": {"minecraft:painting/variant": variant_id}}
        for name, variant_id in ids.items()
    })
