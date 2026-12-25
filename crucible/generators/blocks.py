"""Custom blocks.

A custom block is a vanilla block (the base) covered by an item display with the custom model:

1. The item is an invisible item frame. Using it triggers the `placed_block` advancement.
2. That replaces the frame with the base block and the display.
3. Every tick, each display checks its base block. Once that is gone, the display drops the
   block's loot and disappears.
"""

from ..models import Block
from .base import PackContext
from .common import (
    BLOCK_ITEM_BASE, base_block, block_item_model, block_stack, block_tag, compact, custom_model,
    data_path, frame_tag, has_26_3_format, loot_table, resolve, write_function, write_give_function,
    write_item_model, write_texture,
)

# The display's turn for where the player looks: the north side ends up facing the player.
FACINGS = [
    ("x_rotation=-45..45,y_rotation=-45..45", "180 0"),
    ("x_rotation=-45..45,y_rotation=45..135", "-90 0"),
    ("x_rotation=-45..45,y_rotation=135..-135", "0 0"),
    ("x_rotation=-45..45,y_rotation=-135..-45", "90 0"),
    ("x_rotation=45..90", "0 -90"),
    ("x_rotation=-90..-45", "0 90"),
]
NEIGHBOURS = ["~1 ~ ~", "~-1 ~ ~", "~ ~1 ~", "~ ~-1 ~", "~ ~ ~1", "~ ~ ~-1"]

# How a block is held and shown in the inventory; vanilla blocks use the same.
BLOCK_MODEL_PARENT = "minecraft:block/block"


def generate(ctx: PackContext, blocks: list[Block]) -> None:
    write_shared_functions(ctx, blocks)
    write_give_function(ctx, "blocks", {block.id: block_stack(ctx, block) for block in blocks})
    for block in blocks:
        write_block(ctx, block)
        write_model(ctx, block)


def write_shared_functions(ctx: PackContext, blocks: list[Block]) -> None:
    ns = ctx.namespace
    ctx.data.append_line(
        data_path(ctx, "function", "tick", "mcfunction"),
        f"execute as @e[type=minecraft:item_display,tag={ns}.block] at @s run function {ns}:blocks/tick",
    )
    holds_frame = {"predicate": {"items": BLOCK_ITEM_BASE}}
    if has_26_3_format(ctx):
        holds_frame = {"type": "minecraft:match_tool", **holds_frame}
    else:
        holds_frame = [{"condition": "minecraft:match_tool", **holds_frame}]
    ctx.data.write_json(data_path(ctx, "advancement", "placed_block"), {
        "criteria": {
            "placed": {
                "trigger": "minecraft:item_used_on_block",
                "conditions": {"location": holds_frame},
            },
        },
        "rewards": {"function": f"{ns}:blocks/placed"},
    })
    # The tag remembers who placed it, for the direction and for giving the item back.
    write_function(ctx, "blocks/placed", [
        f"advancement revoke @s only {ns}:placed_block",
        f"tag @s add {ns}.placer",
        f"execute as @e[type=minecraft:item_frame,tag={frame_tag(ctx)},distance=..16] at @s"
        f" align xyz positioned ~0.5 ~0.5 ~0.5 run function {ns}:blocks/convert",
        f"tag @s remove {ns}.placer",
    ])
    # Runs as the frame, in the middle of its block.
    write_function(ctx, "blocks/convert", [
        *(f"execute if entity @s[tag={block_tag(ctx, block)}] run function {ns}:blocks/{block.id}/place"
          for block in blocks),
        "kill @s",
    ])
    write_function(ctx, "blocks/tick", [
        f"execute if entity @s[tag={block_tag(ctx, block)}] run function {ns}:blocks/{block.id}/tick"
        for block in blocks
    ])


def write_block(ctx: PackContext, block: Block) -> None:
    ns, folder = ctx.namespace, f"blocks/{block.id}"
    base = base_block(block)
    new = f"{ns}.new"

    display = {
        "Tags": [f"{ns}.block", block_tag(ctx, block), new],
        "Rotation": [180.0, 0.0],
        # Inside the base block there is no light, so the display brings its own.
        "brightness": {"sky": 15, "block": block.luminance},
        "transformation": {
            "left_rotation": [0.0, 0.0, 0.0, 1.0],
            "right_rotation": [0.0, 0.0, 0.0, 1.0],
            "translation": [0.0, 0.0, 0.0],
            "scale": [1.002, 1.002, 1.002],  # just enough to cover the base block
        },
        "item": {
            "id": BLOCK_ITEM_BASE,
            "count": 1,
            "components": {"minecraft:item_model": block_item_model(ctx, block)},
        },
    }
    # Something else is in the way, such as a torch: give the item back and leave it alone.
    place = [
        f"execute unless block ~ ~ ~ #minecraft:replaceable run return run"
        f" loot give @a[tag={ns}.placer,gamemode=!creative] loot {ns}:give/blocks/{block.id}",
        f"setblock ~ ~ ~ {base}",
        f"summon minecraft:item_display ~ ~ ~ {compact(display)}",
        f"playsound {block.placeSound.strip() or 'minecraft:block.stone.place'} block @a ~ ~ ~",
    ]
    selector = f"@e[type=minecraft:item_display,tag={new},distance=..0.1]"
    if block.directional:
        place += [
            f"execute if entity @a[tag={ns}.placer,{looking}] as {selector} at @s run rotate @s {turn}"
            for looking, turn in FACINGS
        ]
    place.append(f"tag {selector} remove {new}")
    write_function(ctx, f"{folder}/place", place)

    # Neighbouring light blocks make it shine. They are one level weaker, like light itself.
    light = f"minecraft:light[level={block.luminance - 1}]" if block.luminance > 1 else None
    tick = [f"execute if block ~ ~ ~ #minecraft:replaceable run return run function {ns}:{folder}/break"]
    dropped = "@e[type=minecraft:item,sort=nearest,limit=1,distance=..1,nbt={Age:"
    broken = [
        # Remove the base block's own drop. It is one tick old if a player did not break it.
        f"tag {dropped}0s}}] add {ns}.drop",
        f"execute unless entity @e[type=minecraft:item,tag={ns}.drop,distance=..1] run"
        f" tag {dropped}1s}}] add {ns}.drop",
        f"kill @e[type=minecraft:item,tag={ns}.drop,distance=..1]",
        f"loot spawn ~ ~ ~ loot {ns}:blocks/{block.id}",
        "kill @s",
    ]
    if light:
        tick += [f"execute if block {at} minecraft:air run setblock {at} {light}" for at in NEIGHBOURS]
        broken += [f"execute if block {at} {light} run setblock {at} minecraft:air" for at in NEIGHBOURS]
    write_function(ctx, f"{folder}/tick", tick)
    write_function(ctx, f"{folder}/break", broken)

    drop = resolve(ctx, block.drop, f'Block "{block.name}"') if block.drop.strip() else block_stack(ctx, block)
    ctx.data.write_json(data_path(ctx, "loot_table", f"blocks/{block.id}"), loot_table(ctx, drop))


def write_model(ctx: PackContext, block: Block) -> None:
    if block.modelType == "custom":
        if not block.model:
            return
        texture = write_texture(ctx, f"item/block/{block.id}", block.texture) if block.texture else None
        write_item_model(ctx, f"block/{block.id}", custom_model(block.model, texture, f'Block "{block.name}"'))
        return

    sides = {side: getattr(block.textures, side) for side in type(block.textures).model_fields}
    textures = {
        side: write_texture(ctx, f"item/block/{block.id}_{side}", asset) for side, asset in sides.items() if asset
    }
    if not textures:
        return
    first = next(iter(textures.values()))  # sides without a texture borrow this one
    faces = {"up": "top", "down": "bottom", "north": "north", "south": "south", "east": "east", "west": "west"}
    write_item_model(ctx, f"block/{block.id}", {
        "parent": BLOCK_MODEL_PARENT,
        "textures": {
            "particle": first,
            **{face: textures.get(side, first) for face, side in faces.items()},
        },
        "elements": [
            {
                "from": [0, 0, 0],
                "to": [16, 16, 16],
                "faces": {face: {"uv": [0, 0, 16, 16], "texture": f"#{face}"} for face in faces},
            },
        ],
    })
