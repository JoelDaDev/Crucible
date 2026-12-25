from ..models import EquipmentSet
from .base import PackContext
from .common import (
    asset_path, equipment_pieces, equipment_stack, piece_texture, write_give_function, write_item_model,
    write_texture,
)


def generate(ctx: PackContext, equipment_sets: list[EquipmentSet]) -> None:
    """Write the armor's textures and models and the give_equipment function.

    The pieces are diamond armor with custom components, see `common.equipment_stack`.
    """
    write_give_function(ctx, "equipment", {
        f"{equipment_set.id}_{piece}": equipment_stack(ctx, equipment_set, piece)
        for equipment_set in equipment_sets
        for piece in equipment_pieces(equipment_set)
    })
    for equipment_set in equipment_sets:
        write_item_textures(ctx, equipment_set)
        write_worn_textures(ctx, equipment_set)


def write_item_textures(ctx: PackContext, equipment_set: EquipmentSet) -> None:
    for piece in equipment_pieces(equipment_set):
        if asset := piece_texture(equipment_set, piece):
            name = f"equipment/{equipment_set.id}_{piece}"
            texture = write_texture(ctx, f"item/{name}", asset)
            write_item_model(ctx, name, {"parent": "minecraft:item/generated", "textures": {"layer0": texture}})


def write_worn_textures(ctx: PackContext, equipment_set: EquipmentSet) -> None:
    textures = {
        "humanoid": equipment_set.textureHumanoid,
        "humanoid_leggings": equipment_set.textureHumanoidLeggings,
        "horse_body": equipment_set.textureHorseArmorModel if equipment_set.includeHorseArmor else None,
    }
    layers = {}
    for layer, asset in textures.items():
        if asset:
            write_texture(ctx, f"entity/equipment/{layer}/{equipment_set.id}", asset)
            layers[layer] = [{"texture": f"{ctx.namespace}:{equipment_set.id}"}]
    if layers:
        ctx.resources.write_json(asset_path(ctx, "equipment", equipment_set.id), {"layers": layers})
