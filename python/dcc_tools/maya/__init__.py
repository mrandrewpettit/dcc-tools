"""
dcc_tools.maya - General Maya utilities

Reusable Maya utilities for viewport management, UI dialogs, and scene utilities.
"""

# Import viewport utilities
from .viewport import (
    set_render_viewport_quality,
    set_texture_display,
    toggle_lights,
    toggle_nurbs_visibility,
    toggle_vertex_color_display
)

# Import UI utilities
from .ui import (
    prompt_text,
    show_confirm,
    show_error,
    show_info,
    show_success
)

# Import general utilities
from .utils import (
    get_project_path,
    get_rand_color,
    get_selected_meshes
)

__version__ = '1.0.0'

__all__ = [
    # Viewport
    'set_render_viewport_quality',
    'set_texture_display',
    'toggle_lights',
    'toggle_nurbs_visibility',
    'toggle_vertex_color_display',
    # UI
    'prompt_text',
    'show_confirm',
    'show_error',
    'show_info',
    'show_success',
    # Utils
    'get_project_path',
    'get_rand_color',
    'get_selected_meshes',
]
