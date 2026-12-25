from zlib import crc32

from ..models import Structure
from .base import PackContext
from .common import data_path, full_id

HEIGHTMAPS = {
    "motion_blocking": "MOTION_BLOCKING",
    "motion_blocking_no_leaves": "MOTION_BLOCKING_NO_LEAVES",
    "ocean_floor": "OCEAN_FLOOR",
    "ocean_floor_worldgen": "OCEAN_FLOOR_WG",
    "world_surface": "WORLD_SURFACE",
    "world_surface_worldgen": "WORLD_SURFACE_WG",
}


def generate(ctx: PackContext, structures: list[Structure]) -> None:
    """Write each structure as a one-piece jigsaw structure that generates in its biomes."""
    for structure in structures:
        write_structure(ctx, structure)


def write_structure(ctx: PackContext, structure: Structure) -> None:
    owner = f'Structure "{structure.name}"'
    if not structure.nbt:
        raise ValueError(f"{owner} has no NBT file")
    if structure.separation >= structure.spacing:
        raise ValueError(f"{owner}: separation must be smaller than spacing")

    structure_id = f"{ctx.namespace}:{structure.id}"
    biome_tag = f"has_structure/{structure.id}"
    ctx.data.write_bytes(data_path(ctx, "structure", structure.id, "nbt"), structure.nbt.data)
    # A tag may mix biomes and other biome tags; a list in the structure itself may not.
    ctx.data.write_json(
        data_path(ctx, "tags/worldgen/biome", biome_tag), {"values": [full_id(b) for b in structure.biomes]}
    )
    ctx.data.write_json(data_path(ctx, "worldgen/structure", structure.id), {
        "type": "minecraft:jigsaw",
        "biomes": f"#{ctx.namespace}:{biome_tag}",
        "step": structure.step,
        "terrain_adaptation": structure.terrainAdaptation,
        "spawn_overrides": {},
        "start_pool": structure_id,
        "size": 1,
        "start_height": {"absolute": structure.startHeight},
        "project_start_to_heightmap": HEIGHTMAPS[structure.projectedStart],
        "max_distance_from_center": 80,
        "use_expansion_hack": False,
    })
    ctx.data.write_json(data_path(ctx, "worldgen/template_pool", structure.id), {
        "fallback": "minecraft:empty",
        "elements": [
            {
                "weight": 1,
                "element": {
                    "element_type": "minecraft:single_pool_element",
                    "location": structure_id,
                    "processors": "minecraft:empty",
                    "projection": "rigid",
                },
            },
        ],
    })
    ctx.data.write_json(data_path(ctx, "worldgen/structure_set", structure.id), {
        "structures": [{"structure": structure_id, "weight": 1}],
        "placement": {
            "type": "minecraft:random_spread",
            "spacing": structure.spacing,
            "separation": structure.separation,
            # Different for every structure, or they would all pick the same places.
            "salt": crc32(structure_id.encode()) & 0x7FFFFFFF,
        },
    })
