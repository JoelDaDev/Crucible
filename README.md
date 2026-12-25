# Crucible

A visual editor for Minecraft datapacks and resource packs. One Python project that runs as a
website or as a desktop app.

## Setup

You need Python 3.12+ and Node.js with npm (Node only builds the frontend).

**Linux** (on Arch: `sudo pacman -S python nodejs npm`)

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e '.[qt,dev]'
cd frontend && npm install && npm run build && cd ..
```

**Windows** (PowerShell)

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
cd frontend; npm install; npm run build; cd ..
```

The build goes to `crucible/static/`, which FastAPI serves. Rebuild after frontend changes.

## Website

```bash
crucible-web
```

Then open <http://127.0.0.1:7842>. Use `--host` and `--port` to change the address. The server
keeps no project data: saving and exporting are downloads, loading is a file picker.

## Desktop app

```bash
crucible-desktop
```

- **Linux / KDE:** uses the Qt backend, which the `qt` extra installs (PyQt6 and
  PyQt6-WebEngine, inside the virtual environment). Set `PYWEBVIEW_GUI=gtk` to use GTK instead.
- **Windows:** uses the WebView2 runtime, which is part of Windows 11 and current Windows 10. The
  `qt` extra is not needed.

## Game data

The dropdowns use vanilla ID lists, looked up per pack version in this order:

1. `{version}_data.json` in the local folder
2. a download, which is then kept in that folder

| Variable | Default |
|---|---|
| `CRUCIBLE_GAMEDATA_DIR` | Linux: `~/.local/share/crucible/gamedata`, Windows: `%LOCALAPPDATA%\crucible\gamedata` |
| `CRUCIBLE_GAMEDATA_URL` | `https://joeldadev.github.io/Dripstone/data` |

Without data everything still works; the dropdowns are then plain text inputs. To refresh the
lists, delete the files in the folder.

## Frontend development

Run the backend and the Vite dev server side by side, then open the address Vite prints:

```bash
crucible-web
```

```bash
cd frontend && npm run dev
```

Vite forwards `/api` to port 7842. Everything that differs between website and desktop is in
`frontend/src/platform.js`.

## Tests

```bash
pytest
```

## Checks before export

**Export Pack** first looks for problems (`crucible/checks.py`) and lists them with a link to each
entry. Errors break something in the game: an ID that doesn't exist, a recipe without a result, a
texture that isn't a PNG. Many of them stop a world from loading. Warnings are things that work but
look unintended, such as an item without a texture. You can export anyway, unless a generator
can't handle the entry.

A recipe that takes the same items as a vanilla one is also a warning. Tags count as the items in
them, and custom items as flint (`crucible/vanilla_recipes.py`). If two recipes fit, Minecraft uses
the one whose name comes first in the alphabet, whatever its namespace.

Not checked: block states such as `[axis=x]`, vanilla recipes that depend on an item's data, such as
repairing tools, and vanilla IDs and tags that the game data has no list for. The app says so if a
list is missing.

## Using an exported pack

Put the datapack in the world's `datapacks` folder and the resource pack in `resourcepacks`, then
run one of these (`my_pack` is the namespace):

| Command | Gives |
|---|---|
| `/function my_pack:give_items` | all custom items |
| `/function my_pack:give_blocks` | all custom blocks |
| `/function my_pack:give_equipment` | all armor |
| `/function my_pack:give_paintings` | all paintings |

- Custom items are flint with other components. Recipes match ingredients by item type only, so a
  recipe that uses a custom item also accepts plain flint.
- An item with durability does not stack, whatever its max stack size says.
- A set's durability is the chestplate's. The other pieces follow the vanilla ratio 11:16:15:13.
- Structures and paintings need a world restart; structures only appear in new chunks.

## Project files

`formatVersion` in a `.crucible.json` file says how the file is structured. Older files are converted
when they are loaded, and files from a newer Crucible are refused with a message. When a change to
`models.py` would break existing files, raise the number and add a conversion in
`crucible/migrations.py`. A new field with a default doesn't need that.

## Generators

Everything that produces Minecraft output lives in `crucible/generators/`, with a `generate`
function per file. What several of them need, such as the custom item stacks, is in `common.py`. A
generator that raises `NotImplementedError` is skipped, and the app says so.

**New Minecraft versions** go in `Project.version` (`models.py`), `PACK_FORMATS`
(`generators/base.py`) and `VERSIONS` (`frontend/src/options.js`), plus a data file in Dripstone. If a
file format changed, check `ctx.data_format`, as `has_26_3_format` in `common.py` does.

**Pack generators** (`pack.py`, `blocks.py`, `items.py`, `recipes.py`, `paintings.py`,
`structures.py`, `equipment.py`) get a context `ctx` and, except for `pack.py`, the list of entries.

| Use | For |
|---|---|
| `ctx.project`, `ctx.namespace`, `ctx.author` | project details |
| `ctx.data_format`, `ctx.resource_format` | pack formats as `(major, minor)` |
| `ctx.data`, `ctx.resources` | the datapack and the resource pack |

Write to either pack with a path relative to its root:

| Method | |
|---|---|
| `write_json(path, value)` | formatted JSON |
| `write_text(path, text)` | UTF-8 text |
| `write_bytes(path, raw)` | raw bytes, such as `block.texture.data` |
| `append_line(path, line)` | adds a line to a file that several generators share |

The `write_*` methods refuse to write the same path twice.

- `pack` runs first, on every export. The others run in the order above, if they have entries.
- File fields are `None` or have `.filename` and `.data` (raw bytes, not base64).
- Fields hidden in the editor keep their values, so check `modelType`, `type`, `isFood` and
  `includeHorseArmor` before using the fields that depend on them.
- Any exception other than `NotImplementedError` stops the export. The app shows the generator and
  the message, and the traceback goes to the server log.

**Tool generators** (`tools/potion.py`, `tools/text.py`) get the form as `data` and return the
command as a string.

Restart the server after editing a generator.

## License

Copyright (C) 2026 JoelDaDev

Crucible is free software under the GNU Affero General Public License, version 3 or later. See
`LICENSE`.

Additional term under section 7(b): versions of Crucible that you share or host must keep the credit
"Based on Crucible by JoelDaDev" in the README and, if they have an interface, somewhere users can
see it, such as the About page.

Packs you make with Crucible are yours. You may use, share and sell them however you like, including
the parts that Crucible generates.