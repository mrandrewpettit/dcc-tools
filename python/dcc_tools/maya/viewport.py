"""Viewport display utilities for Maya."""
import maya.cmds as cmds


def toggle_nurbs_visibility(log_prefix: str = "") -> None:
    """Toggle NURBS curves and surfaces visibility in all viewports.
    
    Args:
        log_prefix: Optional prefix for log messages (e.g., "[MyPipeline]")
    """
    panels = cmds.getPanel(type="modelPanel")
    
    if not panels:
        print(f"{log_prefix} No active viewports found.".strip())
        return
    
    for panel in panels:
        try:
            # Query current visibility state
            curves_visible = cmds.modelEditor(panel, query=True, nurbsCurves=True)
            surfaces_visible = cmds.modelEditor(panel, query=True, nurbsSurfaces=True)
            
            # Toggle visibility
            cmds.modelEditor(panel, edit=True, nurbsCurves=not curves_visible)
            cmds.modelEditor(panel, edit=True, nurbsSurfaces=not surfaces_visible)
        except Exception as e:
            print(f"{log_prefix} Error toggling NURBS visibility in {panel}: {e}".strip())


def toggle_lights(mode: str = 'all', log_prefix: str = "") -> None:
    """Set viewport lighting mode for all model panels.
    
    Args:
        mode: Lighting mode to set. Either 'default' or 'all'.
              'all' shows all lights in the scene.
              'default' uses default viewport lighting.
        log_prefix: Optional prefix for log messages (e.g., "[MyPipeline]")
    """
    all_panels = cmds.getPanel(type='modelPanel')
    
    # Apply the mode to all panels
    for panel in all_panels:
        try:
            cmds.modelEditor(panel, edit=True, displayLights=mode)
        except Exception as e:
            print(f"{log_prefix} Error setting lights mode in {panel}: {e}".strip())
    
    print(f"{log_prefix} Viewport lighting mode set to: {mode}".strip())


def set_texture_display(enabled: bool = True, log_prefix: str = "") -> None:
    """Enable or disable texture display in all model viewports.
    
    Args:
        enabled: If True, enables texture display. If False, disables it.
        log_prefix: Optional prefix for log messages (e.g., "[MyPipeline]")
    """
    all_panels = cmds.getPanel(type='modelPanel')
    
    # Apply texture display setting to all panels
    for panel in all_panels:
        try:
            cmds.modelEditor(panel, edit=True, displayTextures=enabled)
        except Exception as e:
            print(f"{log_prefix} Error setting texture display in {panel}: {e}".strip())
    
    status = "enabled" if enabled else "disabled"
    print(f"{log_prefix} Viewport texture display {status}".strip())


def set_render_viewport_quality(log_prefix: str = "") -> None:
    """Set viewport quality settings for render scenes.
    
    Enables smooth shading in all model panels and enables multi-sampling.
    
    Args:
        log_prefix: Optional prefix for log messages (e.g., "[MyPipeline]")
    """
    all_panels = cmds.getPanel(type='modelPanel')
    
    # Enable smooth shading in all panels
    for panel in all_panels:
        try:
            cmds.modelEditor(panel, edit=True, smoothShaded=True)
        except Exception as e:
            print(f"{log_prefix} Error setting smooth shading in {panel}: {e}".strip())
    
    # Enable multi-sampling globally
    try:
        cmds.setAttr("hardwareRenderingGlobals.multiSampleEnable", True)
        print(f"{log_prefix} Viewport quality settings applied: smooth shading enabled, multi-sampling enabled".strip())
    except Exception as e:
        print(f"{log_prefix} Error setting multi-sampling: {e}".strip())


def toggle_vertex_color_display(log_prefix: str = "") -> None:
    """Toggle vertex color display for selected objects in viewport.
    
    Toggles between:
    - ON: displayColors=1, displayColorChannel='None'
    - OFF: displayColors=0, displayColorChannel='Ambient+Diffuse'
    
    Args:
        log_prefix: Optional prefix for log messages (e.g., "[MyPipeline]")
    """
    # Get selected objects
    selected = cmds.ls(selection=True, type='transform')
    
    if not selected:
        print(f"{log_prefix} No objects selected. Please select objects to toggle vertex color display.".strip())
        return
    
    # Get all shapes from selected objects
    all_shapes = []
    for obj in selected:
        shapes = cmds.listRelatives(obj, shapes=True, fullPath=True) or []
        all_shapes.extend(shapes)
    
    if not all_shapes:
        print(f"{log_prefix} No shapes found on selected objects.".strip())
        return
    
    # Check current state of first shape to determine toggle direction
    first_shape = all_shapes[0]
    try:
        current_state = cmds.getAttr(f"{first_shape}.displayColors")
    except Exception as e:
        print(f"{log_prefix} Error reading display state: {e}".strip())
        return
    
    # Toggle to opposite state
    new_state = 0 if current_state else 1
    new_channel = 'Ambient+Diffuse' if new_state == 0 else 'None'
    
    # Apply to all shapes
    shapes_updated = 0
    for shape in all_shapes:
        try:
            cmds.setAttr(f"{shape}.displayColors", new_state)
            cmds.setAttr(f"{shape}.displayColorChannel", new_channel, type='string')
            shapes_updated += 1
        except Exception as e:
            print(f"{log_prefix} Warning: Could not update {shape}: {e}".strip())
    
    state_text = "ON" if new_state else "OFF"
    print(f"{log_prefix} Vertex color display {state_text} for {shapes_updated} shape(s)".strip())
