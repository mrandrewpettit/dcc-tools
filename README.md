# Global DCC Tools

Pipeline-agnostic tools shared across DCC Launcher clients. Client-specific tooling (e.g. `prorigs`) lives in each client's `00_dcc_launcher_profile` and builds on top of these.

The launcher expects this repo's `python/` folder at `<launcher_root>/tools/python`; link it there (see the dcc-launcher README, "Shared Tools").

## Layout

```
tools/
└── python/
    └── dcc_tools/
        ├── qt.py        # PySide6/PySide2 QtWidgets shim, open_directory()
        └── maya/
            ├── constants.py  # Color spaces, texture/material types
            ├── viewport.py
            ├── commands/     # Arnold material workflow, textures, USD, references
            ├── ui/           # Dialogs
            └── utils/        # Color, scene, material, Arnold shader network
```

## Opting In

The launcher resolves `${TOOLS_DIR}` to this folder and sets `DCC_TOOLS_DIR` on every launch. Add the tools paths ahead of the client's own paths in `client.json`:

```json
{
  "additional_environment": {
    "PYTHONPATH": "${TOOLS_DIR}/python;${CLIENT_DIR}/python"
  }
}
```

## dcc_tools.maya

### Viewport (`dcc_tools.maya.viewport`)
- `toggle_lights(mode, log_prefix)` - Control viewport lighting
- `set_texture_display(enabled, log_prefix)` - Enable/disable texture display
- `set_render_viewport_quality(log_prefix)` - Set quality settings for rendering
- `toggle_nurbs_visibility(log_prefix)` - Toggle NURBS visibility
- `toggle_vertex_color_display(log_prefix)` - Toggle vertex color display

### UI Dialogs (`dcc_tools.maya.ui`)
- `show_error(message, title)` - Display error dialogs
- `show_success(message, title)` - Display success dialogs
- `show_info(message, title)` - Display info dialogs
- `show_confirm(message, title, ...)` - Display confirmation dialogs
- `prompt_text(message, title, ...)` - Display text input prompts

### Utilities (`dcc_tools.maya.utils`)
- `get_rand_color()` - Generate random RGB colors
- `get_project_path()` - Get current Maya project path
- `get_selected_meshes()` - Get selected mesh transforms
- `get_project_settings_path()` - Per-asset settings JSON: `<project>/<project folder name>.json`
- `create_shading_engine(mat_name, log_prefix)` - Create an empty renderable shading engine
- `create_arnold_material_network(shading_engine, mat_name, mat_type)` - Build a textured aiStandardSurface network (Dielectric / Metal / Weave)

### Commands (`dcc_tools.maya.commands`)
- `create_arnold_material_workflow(log_prefix, title)` - Prompt for name/type, build an Arnold material and assign it to the selection
- `update_textures(asset_name, log_prefix, error_title)` - Repath file nodes to `sourceimages/<asset>_<shader>_<type>.####.png`
- `usd_export(asset_name, log_prefix, error_title)` - Export selection to `<project>/usd/geo/<asset>.geo.usda`
- `usd_import(log_prefix, error_title)` - Import a USD file from the project
- `toggle_reference(file_path, namespace, log_prefix)` - Add or remove a Maya reference
- `is_referenced(file_path)` / `find_reference_file(file_path)` - Check whether a file is referenced in the scene

## usdkit (separate repo, linked as `tools/usdkit/`)

Standalone USD asset toolkit packaged as a Maya module (asset publisher, geo variants, USDKit shelf).
It has no `dcc_tools` dependency. Opt in per client with:

```json
{
  "additional_environment": {
    "MAYA_MODULE_PATH": "${TOOLS_DIR}/usdkit"
  }
}
```

See the [usdkit repo](https://github.com/mrandrewpettit/usdkit).

```python
import dcc_tools.maya as dm

dm.toggle_lights(mode='all', log_prefix='[MyPipeline]')
dm.show_error('Something went wrong!', title='My Pipeline Error')
meshes = dm.get_selected_meshes()
```

## Design Rules

- **Pipeline-agnostic**: never read client-specific env vars (e.g. `PRORIGS_*`); take values as arguments instead.
- **Customizable logging**: functions accept an optional `log_prefix` so client wrappers can brand output.
- **Type hints**: full type annotations for IDE support.
