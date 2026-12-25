from ..models import Item
from .base import PackContext
from .common import custom_model, item_stack, write_give_function, write_item_model, write_texture


def generate(ctx: PackContext, items: list[Item]) -> None:
    """Write each item's model and the give_items function.

    The items themselves are vanilla items with custom components, see `common.item_stack`.
    """
    write_give_function(ctx, "items", {item.id: item_stack(ctx, item) for item in items})
    for item in items:
        write_model(ctx, item)


def write_model(ctx: PackContext, item: Item) -> None:
    texture = write_texture(ctx, f"item/{item.id}", item.texture) if item.texture else None
    if item.modelType == "custom" and item.model:
        model = custom_model(item.model, texture, f'Item "{item.name}"')
    elif texture:
        parent = "handheld" if item.modelType == "handheld" else "generated"
        model = {"parent": f"minecraft:item/{parent}", "textures": {"layer0": texture}}
    else:
        return  # keeps the look of the base item
    write_item_model(ctx, item.id, model)
