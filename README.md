# Crucible

**Make Minecraft packs without writing JSON.** Crucible is a free visual editor: fill in a few
fields, add your textures and export a datapack and a resource pack that run in vanilla Minecraft.

![The Crucible editor, with a list of custom ruby blocks and one of them open](frontend/src/assets/editor.webp)

## Download

| | |
|---|---|
| **Windows 10 and 11** | [Crucible-windows.zip](https://github.com/JoelDaDev/Crucible/releases/latest/download/Crucible-windows.zip) |
| **Linux** (Ubuntu 22.04 or newer, and similar) | [Crucible-linux.tar.gz](https://github.com/JoelDaDev/Crucible/releases/latest/download/Crucible-linux.tar.gz) |

There is nothing to install. Unpack the whole folder and start **Crucible** inside it.

Windows may show "Windows protected your PC", because the app isn't signed. Choose **More info**, then
**Run anyway**.

## What you can make

- **Blocks** with their own textures or models, light, drops and place sounds
- **Items** with their own look, durability, rarity and food values
- **Recipes** for crafting, smelting, blasting, smoking, campfires, stonecutting and smithing
- **Paintings** from 1×1 to 4×4 blocks
- **Structures** from your own `.nbt` files, placed in the biomes you choose
- **Armor sets**, with horse armor if you want it

There are also two tools that write potion and styled text commands for you.

Before it exports, Crucible checks your project for mistakes, such as an ID that doesn't exist or a
recipe that clashes with a vanilla one.

## Use your packs

1. Put the datapack in your world's `datapacks` folder. For a new world, add it on the **More** tab
   while creating the world.
2. Put the resource pack in the `resourcepacks` folder and turn it on in the game's options.
3. Turn on cheats and run one of these. Replace `my_pack` with your project's namespace.

| Command | Gives you |
|---|---|
| `/function my_pack:give_items` | all your items |
| `/function my_pack:give_blocks` | all your blocks |
| `/function my_pack:give_equipment` | all your armor |
| `/function my_pack:give_paintings` | all your paintings |

## Good to know

- Crucible supports Minecraft Java Edition 26.1 to 26.4. Choose the version in the project's details.
- Custom items are really flint with a new look, so recipes that use one also accept plain flint.
- Items with durability don't stack.
- Paintings and structures need a world restart. Structures only appear in newly explored chunks.
- Settle on your IDs before you play. Items and blocks already in a world keep the old ones.

To see everything in action, load the [showcase project](examples/showcase).

## Help and feedback

Found a bug or have an idea? [Open an issue](https://github.com/JoelDaDev/Crucible/issues). If a pack
doesn't work, attach your `.crucible.json` file.

Want to work on Crucible itself? See [CONTRIBUTING.md](CONTRIBUTING.md).

## Credits

Made by [JoelDaDev](https://github.com/JoelDaDev). Crucible follows mDirt, which was co-created by
[JustJoshinDev](https://github.com/JustJoshinDev) and used a custom block method by
[Admin](https://youtube.com/@WASDBuildTeam). The vanilla IDs and recipes come from
[Dripstone](https://github.com/JoelDaDev/Dripstone).

Not an official Minecraft product. Not approved by or associated with Mojang or Microsoft.

## License

Copyright (C) 2026 JoelDaDev

Crucible is free software under the GNU Affero General Public License, version 3 or later. See
`LICENSE`.

Additional term under section 7(b): versions of Crucible that you share or host must keep the credit
"Based on Crucible by JoelDaDev" in the README and, if they have an interface, somewhere users can
see it, such as the About page.

Packs you make with Crucible are yours. You may use, share and sell them however you like, including
the parts that Crucible generates.
