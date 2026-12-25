# Working on Crucible

Crucible is one Python project that runs as a website and as a desktop app. The backend is FastAPI,
the frontend is Vue 3, and the desktop window is pywebview.

Contributions are welcome and fall under the same license as Crucible, the AGPLv3. For anything
bigger than a small fix, please open an issue first.

## Set up

You need Python 3.12+ and Node.js with npm. Node only builds the frontend.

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

## Run it

| Command | |
|---|---|
| `crucible-desktop` | the desktop app |
| `crucible-web` | the website, at <http://127.0.0.1:7842>. `--host` and `--port` change the address |
| `pytest` | the tests |

- The website keeps no project data: saving and exporting are downloads, and loading is a file picker.
- On Linux the desktop app uses Qt, which the `qt` extra installs. Set `PYWEBVIEW_GUI=gtk` to use GTK
  instead. On Windows it uses WebView2, which is part of Windows 11 and current Windows 10.
- For frontend work, keep `crucible-web` running and start `npm run dev` in `frontend/`, then open the
  address that Vite prints. Vite forwards `/api` to port 7842.

GitHub runs the tests on Linux and Windows on every push. The downloads are built by the **Downloads**
workflow, which is started by hand on the Actions page.

## Where things are

| Path | |
|---|---|
| `crucible/models.py` | the project's fields, defaults and limits |
| `crucible/app.py` | the web API |
| `crucible/desktop.py` | the desktop window, and its save and load dialogs |
| `crucible/checks.py`, `vanilla_recipes.py` | the check before exporting |
| `crucible/migrations.py` | converts older project files |
| `crucible/generators/` | everything that writes Minecraft files |
| `frontend/src/panels/` | the form of each category |
| `frontend/src/platform.js` | everything that differs between website and desktop |

`frontend/src/defaults.js` has to match `models.py`. A test compares them.

## Game data

The dropdowns and checks use lists of vanilla IDs and recipes from
[Dripstone](https://github.com/JoelDaDev/Dripstone), looked up per pack version in this order:

1. `{version}_data.json` and `{version}_recipes.json` in the local folder
2. a download, which is then kept in that folder

| Variable | Default |
|---|---|
| `CRUCIBLE_GAMEDATA_DIR` | Linux: `~/.local/share/crucible/gamedata`, Windows: `%LOCALAPPDATA%\crucible\gamedata` |
| `CRUCIBLE_GAMEDATA_URL` | `https://joeldadev.github.io/Dripstone/data` |

Without data everything still works: the dropdowns are then plain text inputs, and the checks skip
vanilla IDs and recipes. To refresh the lists, delete the files in the folder.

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
(`generators/base.py`) and `VERSIONS` (`frontend/src/options.js`), plus the data files in Dripstone. If a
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
