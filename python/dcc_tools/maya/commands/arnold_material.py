"""Arnold material creation commands with UI workflow."""
import json
from functools import partial
from typing import List, Optional

import maya.cmds as cmds

from ..constants import MATERIAL_TYPE_DIELECTRIC, MATERIAL_TYPE_METAL, MATERIAL_TYPE_WEAVE, SETTINGS_KEY_MATERIALS
from ..ui.dialogs import prompt_text, show_error, show_success
from ..utils import create_arnold_material_network, create_shading_engine, get_project_settings_path, get_rand_color

MATERIAL_TYPE_WINDOW = "DccToolsMaterialType"


def _save_material_type(mat_name: str, mat_type: str, log_prefix: str) -> None:
    """Save material type to the project settings JSON.
    
    Args:
        mat_name: Material name
        mat_type: Material type (Dielectric, Metal or Weave)
        log_prefix: Prefix for log messages
    """
    json_path = get_project_settings_path()
    if not json_path:
        print(f'{log_prefix} Warning: No project set, material type not saved')
        return
    
    data = json.loads(json_path.read_text()) if json_path.exists() else {}
    data.setdefault(SETTINGS_KEY_MATERIALS, {})[mat_name] = {'type': mat_type}
    json_path.write_text(json.dumps(data, indent=4))
    
    print(f'{log_prefix} Saved material type to: {json_path}')


def apply_vertex_colors(selected: List[str], shading_engine: str, log_prefix: str = '[dcc_tools]') -> None:
    """Assign the shading engine and apply a random 'displayColor' vertex color set.
    
    Args:
        selected: List of transform node names
        shading_engine: Name of shading engine to assign
        log_prefix: Prefix for log messages
    """
    cmds.select(selected, replace=True)
    cmds.sets(edit=True, forceElement=shading_engine)
    
    rand_color = get_rand_color()
    cmds.polyColorPerVertex(colorRGB=rand_color, colorDisplayOption=True)
    
    for obj in selected:
        color_sets = cmds.polyColorSet(obj, query=True, allColorSets=True) or []
        
        if not color_sets:
            print(f'{log_prefix} Warning: No color sets found for {obj}')
            continue
        
        try:
            cmds.polyColorSet(
                rename=True,
                colorSet=color_sets[0],
                newColorSet='displayColor'
            )
            print(f'{log_prefix} Renamed color set for {obj}: {color_sets[0]} -> displayColor')
        except RuntimeError as e:
            print(f'{log_prefix} Warning: Could not rename color set for {obj}: {e}')
    
    for obj in selected:
        shapes = cmds.listRelatives(obj, shapes=True, fullPath=True) or []
        for shape in shapes:
            try:
                cmds.setAttr(f'{shape}.displayColors', 1)
                cmds.setAttr(f'{shape}.displayColorChannel', 'None', type='string')
            except Exception as e:
                print(f'{log_prefix} Warning: Could not set display for {shape}: {e}')


def create_arnold_material(
    shading_engine: str,
    mat_name: str,
    mat_type: str,
    selected: Optional[List[str]] = None,
    log_prefix: str = '[dcc_tools]',
    title: str = 'Create Material'
) -> None:
    """Create Arnold material with complete shader network and assign it.
    
    Args:
        shading_engine: Name of the shading engine
        mat_name: Material name
        mat_type: Material type (Dielectric, Metal or Weave)
        selected: Optional list of objects or faces to assign the material to
        log_prefix: Prefix for log messages
        title: Title for dialogs
    """
    create_arnold_material_network(shading_engine, mat_name, mat_type)
    _save_material_type(mat_name, mat_type, log_prefix)
    
    message = f'Successfully created "{mat_name}" material and shading nodes'
    if selected:
        cmds.sets(selected, edit=True, forceElement=shading_engine)
        message += f'\n\nAssigned to {len(selected)} selected item(s)'
    
    show_success(message, title=title)


# UI Dialog Functions
_radio_group = None  # Module-level variable for radio group


def _on_accept(shading_engine: str, mat_name: str, selected: List[str], log_prefix: str, title: str, *args) -> None:
    """Handle material type dialog accept."""
    selected_radio = cmds.radioCollection(_radio_group, query=True, select=True)
    mat_type = cmds.radioButton(selected_radio, query=True, label=True)
    cmds.deleteUI(MATERIAL_TYPE_WINDOW, window=True)
    
    create_arnold_material(shading_engine, mat_name, mat_type, selected, log_prefix, title)


def _on_cancel(log_prefix: str, *args) -> None:
    """Handle material type dialog cancel."""
    print(f"{log_prefix} Material creation canceled")
    cmds.deleteUI(MATERIAL_TYPE_WINDOW, window=True)


def _show_material_type_dialog(
    shading_engine: str,
    mat_name: str,
    selected: List[str],
    log_prefix: str,
    title: str
) -> None:
    """Show material type selection dialog."""
    global _radio_group
    
    if cmds.window(MATERIAL_TYPE_WINDOW, exists=True):
        cmds.deleteUI(MATERIAL_TYPE_WINDOW, window=True)
    
    cmds.window(MATERIAL_TYPE_WINDOW, title="Select Material Type", widthHeight=(300, 150))
    cmds.columnLayout(adjustableColumn=True)
    
    cmds.text(label=f'Create {mat_name}', align='center', height=30)
    
    _radio_group = cmds.radioCollection()
    cmds.radioButton(label=MATERIAL_TYPE_DIELECTRIC, select=True)
    cmds.radioButton(label=MATERIAL_TYPE_METAL)
    cmds.radioButton(label=MATERIAL_TYPE_WEAVE)
    
    cmds.separator(height=10, style='none')
    
    cmds.rowLayout(numberOfColumns=2, columnWidth2=(150, 150))
    cmds.button(
        label="Accept",
        command=partial(_on_accept, shading_engine, mat_name, selected, log_prefix, title)
    )
    cmds.button(label="Cancel", command=partial(_on_cancel, log_prefix))
    
    cmds.showWindow(MATERIAL_TYPE_WINDOW)


def create_arnold_material_workflow(log_prefix: str = '[dcc_tools]', title: str = 'Create Material') -> None:
    """Launch the Arnold material creation workflow.
    
    This function:
    1. Gets selected objects
    2. Prompts for material name
    3. Creates Hypershade tab
    4. Shows material type dialog
    5. Creates complete material network
    
    Args:
        log_prefix: Prefix for log messages
        title: Title for dialogs
    """
    selected = cmds.ls(selection=True, type='transform')
    
    # If no objects selected, check for face selections
    if not selected:
        face_selection = cmds.filterExpand(selectionMask=34)  # 34 = polygon faces
        if face_selection:
            selected = face_selection
        else:
            show_error('No objects or faces selected.', title=title)
            return
    
    mat_name = prompt_text(message='Name of material:', title=title)
    
    if not mat_name:
        print(f'{log_prefix} Material creation canceled')
        return
    
    mat_name = mat_name.strip()
    
    if not mat_name:
        show_error('Material name cannot be empty', title=title)
        return
    
    if ' ' in mat_name:
        show_error('Material name must be a single word (no spaces)', title=title)
        return
    
    mat_name = mat_name[0].upper() + mat_name[1:]
    
    try:
        cmds.HypershadeWindow()
        cmds.nodeEditor("hyperShadePrimaryNodeEditor", edit=True, createTab=[-1, mat_name])
    except Exception as e:
        print(f'{log_prefix} Warning: Could not create Hypershade tab: {e}')
    
    shading_engine = create_shading_engine(mat_name, log_prefix=log_prefix)
    
    _show_material_type_dialog(shading_engine, mat_name, selected, log_prefix, title)
