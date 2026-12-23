"""Scene utility functions for Maya."""
from pathlib import Path
from typing import List, Optional

import maya.cmds as cmds


def get_project_path() -> Optional[Path]:
    """Get the current Maya project path.
    
    Returns:
        Path object or None if no project is set
    """
    project_path = cmds.workspace(q=True, rootDirectory=True)
    if not project_path:
        return None
    return Path(project_path)


def get_project_settings_path() -> Optional[Path]:
    """Get the per-asset settings JSON path: <project>/<project folder name>.json.
    
    Returns:
        Path to the JSON file (may not exist yet), or None if no project is set
    """
    project_path = get_project_path()
    if not project_path:
        return None
    return project_path / f'{project_path.name}.json'


def get_selected_meshes() -> List[str]:
    """Get list of selected mesh transforms.
    
    Returns:
        List of mesh transform node paths
    """
    selected = cmds.ls(selection=True, type='transform', long=True)
    selected_meshes = []
    
    for obj in selected:
        shapes = cmds.listRelatives(obj, shapes=True, fullPath=True) or []
        for shape in shapes:
            if cmds.objectType(shape) == 'mesh':
                selected_meshes.append(obj)
                break
    
    return selected_meshes
