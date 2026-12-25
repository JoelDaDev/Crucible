# Showcase project

`crucible_test.crucible.json` uses every category and every option type in Crucible. Load it with
**Load Project**. The files in `assets/` are already inside it; they are here for trying the file
fields by hand.

## Set up

1. Load the project and press **Export Pack**.
2. Put the datapack in a new world's `datapacks` folder and the resource pack in `resourcepacks`.
   Add the datapack while creating the world, so that structures generate from the start.
3. Turn on the resource pack and cheats.

The project is set to 26.1.

## Check in the game

**Blocks** (`/function crucible_test:give_blocks`)

- [ ] Ruby Ore: same texture on all sides, drops a Ruby
- [ ] Block of Ruby: only a top texture, which the other sides borrow; drops itself
- [ ] Ruby Lantern: lights up its surroundings (15), different top and sides
- [ ] Compass Block: **N** faces you when placed, letters upright, T on top; try all four
      directions, the floor and the ceiling. Glows weakly (7)
- [ ] Ruby Crate: custom model with posts sticking out, drops Ruby Boots
- [ ] Mystery Block: no texture, looks like a bookshelf, drops a diamond

**Items** (`/function crucible_test:give_items`)

- [ ] Ruby Coin: stacks to 16, and its name shows quotes and № correctly
- [ ] Ruby Wand: held like a tool, has durability
- [ ] Ruby Hammer: custom 3D model, has durability
- [ ] Ruby Apple: can be eaten when full. Ruby Steak: only when hungry
- [ ] Mystery Item: no texture, looks like flint

**Armor** (`/function crucible_test:give_equipment`)

- [ ] Ruby armor: own icons, red with gold details when worn
- [ ] Ruby Horse Armor: shows on a horse
- [ ] Mystery armor: no textures, looks like diamond

**Paintings** (`/function crucible_test:give_paintings`)

- [ ] 1×1, 1×2, 2×1, 4×3 and 4×4; Ruby Valley has no author

**Recipes** (plain flint works wherever a Ruby does)

- [ ] Shaped: 9 Rubies → Block of Ruby; Ruby over 2 sticks → Wand; helmet shape → Ruby Helmet;
      Block of Ruby with 4 redstone around it → 4 Compass Blocks
- [ ] Shapeless: Ruby + redstone → 3 Ruby Dust; 2 planks + chest + Ruby → Ruby Crate
- [ ] Furnace and blast furnace: Ruby Ore → Ruby
- [ ] Smoker and campfire: rotten flesh → Ruby Steak
- [ ] Stonecutter: Ruby → 8 Ruby Coins; cobblestone → 2 gravel
- [ ] Smithing table: amethyst shard + diamond chestplate or diamond horse armor + Ruby → the Ruby version

**Structures** (common on purpose; barrels hold custom items)

- [ ] `/locate structure crucible_test:ruby_hut`: on the surface
- [ ] `/locate structure crucible_test:ruby_vault`: closed room about 40 blocks underground
- [ ] `/locate structure crucible_test:sunken_shrine`: on the ocean floor
