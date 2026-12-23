"""USD import/export commands for Maya."""
from pathlib import Path
from typing import Optional

import maya.cmds as cmds

from ..ui import show_error
from ..utils import get_project_path, get_selected_meshes

DEFAULT_EXPORT_NAME = 'exported_geo'


def usd_export(
    asset_name: Optional[str] = None,
    log_prefix: str = '[dcc_tools]',
    error_title: str = 'Error'
) -> Optional[str]:
    """Export selected geometry to <project>/usd/geo/<asset_name>.geo.usda.
    
    Args:
        asset_name: Base name for the exported file. Falls back to 'exported_geo'.
        log_prefix: Prefix for log messages
        error_title: Title for error dialogs
    
    Returns:
        Exported file path, or None on failure
    """
    try:
        project_path = get_project_path()
        if not project_path:
            show_error('No project set. Please set a project first.', title=error_title)
            return None
        
        selected_meshes = get_selected_meshes()
        if not selected_meshes:
            show_error('No geometry selected for export', title=error_title)
            return None
        
        geo_directory = project_path / 'usd' / 'geo'
        geo_directory.mkdir(parents=True, exist_ok=True)
        
        if not asset_name:
            cmds.warning(f"{log_prefix} No asset name set. Using default name '{DEFAULT_EXPORT_NAME}'")
            asset_name = DEFAULT_EXPORT_NAME
        
        file_path = str(geo_directory / f'{asset_name}.geo.usda')
        
        cmds.mayaUSDExport(
            file=file_path,
            exportDisplayColor=True,
            exportColorSets=True,
            exportMaterials=False,
            defaultUSDFormat='usda',
            kind='group',
            selection=True,
            defaultMeshScheme="catmullClark"
        )
        
        print(f"{log_prefix} Successfully exported {len(selected_meshes)} mesh(es) to {file_path}")
        return file_path
    except Exception as e:
        show_error(f'Error exporting USD: {e}', title=error_title)
        return None


def usd_import(log_prefix: str = '[dcc_tools]', error_title: str = 'Error') -> Optional[str]:
    """Import USD geometry, opening a file dialog at the project's geom directory.
    
    Args:
        log_prefix: Prefix for log messages
        error_title: Title for error dialogs
    
    Returns:
        Imported file path, or None if cancelled or failed
    """
    try:
        project_path = get_project_path()
        if not project_path:
            show_error('No project set. Please set a project first.', title=error_title)
            return None
        
        geom_directory = project_path / 'geom'
        start_dir = str(geom_directory if geom_directory.exists() else project_path)
        
        file_path = cmds.fileDialog2(
            fileMode=1,
            caption="Import USD",
            startingDirectory=start_dir,
            fileFilter="USD Files (*.usda *.usdc *.usd);;USD ASCII (*.usda);;USD Binary (*.usdc);;All Files (*.*)"
        )
        
        if not file_path:
            print(f"{log_prefix} Import canceled")
            return None
        
        file_path = file_path[0]
        
        if not Path(file_path).is_file():
            show_error(f'File does not exist:\n{file_path}', title=error_title)
            return None
        
        cmds.mayaUSDImport(
            file=file_path,
            preferredMaterial='blinn'
        )
        
        print(f"{log_prefix} Successfully imported from {file_path}")
        return file_path
    except Exception as e:
        error_msg = f'Error importing USD: {e}'
        print(f'{log_prefix} {error_msg}')
        show_error(error_msg, title=error_title)
        return None
