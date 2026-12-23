"""Texture update utilities for Maya.

This module provides functionality to update texture file paths for selected objects
based on a standardized naming convention: PropName_ShadingEngine_TextureType.####.png
"""
import logging
import os
import re
from pathlib import Path
from typing import List, Optional

import maya.cmds as cmds

from ..constants import (
    COLORSPACE_RAW,
    COLORSPACE_SRGB,
    TEXTURE_FILE_PATTERN,
    TEXTURE_TYPE_DIFFUSE
)
from ..ui.dialogs import show_error
from ..utils import get_project_path
from ..viewport import set_texture_display

logger = logging.getLogger(__name__)
def flush_arnold_textures() -> bool:
    """Flush Arnold texture cache.
    
    Returns:
        True if successful, False otherwise
    """
    try:
        if not cmds.pluginInfo('mtoa', query=True, loaded=True):
            logger.warning("Arnold plugin not loaded, skipping texture flush")
            return False
        
        cmds.arnoldFlushCache(textures=True)
        logger.info("Successfully flushed Arnold texture cache")
        return True
    except Exception as e:
        logger.error(f"Failed to flush Arnold textures: {e}")
        return False

def locate_texture_file(
    folder_path: Path,
    asset_name: str,
    shading_engine: str,
    texture_type: str
) -> Optional[str]:
    """Locate a texture file matching the naming convention.
    
    Args:
        folder_path: Directory containing texture files
        asset_name: Name of the asset/prop
        shading_engine: Name of the shading engine
        texture_type: Type of texture (Diffuse, Roughness, etc.)
    
    Returns:
        Filename if found, None otherwise
    """
    pattern_str = TEXTURE_FILE_PATTERN.format(
        asset=re.escape(asset_name),
        shader=re.escape(shading_engine),
        type=re.escape(texture_type)
    )
    pattern = re.compile(pattern_str, re.IGNORECASE)
    
    logger.debug(f"Searching for texture: {asset_name}_{shading_engine}_{texture_type}")
    
    try:
        for file_name in os.listdir(folder_path):
            if pattern.match(file_name):
                logger.info(f"Found texture file: {file_name}")
                return file_name
    except OSError as e:
        logger.error(f"Error reading directory {folder_path}: {e}")
    
    logger.warning(f"No texture file found for: {asset_name}_{shading_engine}_{texture_type}")
    return None

def get_file_nodes_from_selection(selected_objects: List[str]) -> List[str]:
    """Get file texture nodes connected to materials on selected objects.
    
    Args:
        selected_objects: List of transform node names
    
    Returns:
        List of unique file node names
    """
    if not selected_objects:
        return []
    
    # Get all shape nodes from transforms
    shapes = []
    for obj in selected_objects:
        obj_shapes = cmds.listRelatives(obj, shapes=True, fullPath=True) or []
        shapes.extend(obj_shapes)
    
    # Get unique shading engines connected to shapes
    shading_engines = set()
    for shape in shapes:
        engines = cmds.listConnections(shape, type='shadingEngine') or []
        shading_engines.update(engines)
    
    # Get all file nodes upstream from shading engines
    file_nodes = set()
    for shading_engine in shading_engines:
        history_nodes = cmds.listHistory(
            shading_engine,
            future=False,
            allConnections=True
        ) or []
        file_nodes.update(
            node for node in history_nodes
            if cmds.nodeType(node) == 'file'
        )
    
    return list(file_nodes)

def _parse_node_name(node_name: str) -> Optional[tuple]:
    """Parse file node name to extract shading engine and texture type.
    
    Args:
        node_name: Name of the file node
    
    Returns:
        Tuple of (shading_engine, texture_type) or None if invalid
    """
    parts = node_name.split('_')
    if len(parts) < 3:
        logger.warning(f"Node {node_name} doesn't follow expected naming convention")
        return None
    
    shading_engine = parts[0]
    texture_type = parts[1]
    return shading_engine, texture_type


def _set_texture_colorspace(node: str, texture_type: str) -> None:
    """Set the appropriate color space for a texture node.
    
    Args:
        node: Name of the file node
        texture_type: Type of texture (diffuse, roughness, etc.)
    """
    colorspace = (
        COLORSPACE_SRGB if texture_type.lower() == TEXTURE_TYPE_DIFFUSE
        else COLORSPACE_RAW
    )
    cmds.setAttr(f"{node}.colorSpace", colorspace, type='string')
    cmds.setAttr(f"{node}.ignoreColorSpaceFileRules", 1)


def _update_display_colors(selected_objects: List[str]) -> None:
    """Update viewport display color settings for selected objects.
    
    Args:
        selected_objects: List of transform node names
    """
    for obj in selected_objects:
        shapes = cmds.listRelatives(obj, shapes=True, fullPath=True) or []
        for shape in shapes:
            try:
                cmds.setAttr(f"{shape}.displayColors", 0)
                cmds.setAttr(f"{shape}.displayColorChannel", 'Ambient+Diffuse', type='string')
            except Exception as e:
                logger.warning(f"Could not set display colors on {shape}: {e}")


def update_textures(
    asset_name: str,
    log_prefix: str = '[dcc_tools]',
    error_title: str = 'Error'
) -> None:
    """Update texture file paths for selected objects.
    
    This function:
    1. Flushes Arnold texture cache
    2. Locates texture files matching the naming convention
    3. Updates file node paths
    4. Sets appropriate color spaces
    5. Updates viewport display settings
    
    Args:
        asset_name: Asset name used as the texture file prefix
        log_prefix: Prefix for log messages
        error_title: Title for error dialogs
    """
    # Flush texture cache
    flush_arnold_textures()
    
    if not asset_name:
        show_error('No asset name provided for texture update.', title=error_title)
        return
    
    # Get project path
    project_path = get_project_path()
    if not project_path:
        show_error('No project set. Please set a project first.', title=error_title)
        return
    
    tex_directory = project_path / 'sourceimages'
    if not tex_directory.exists():
        show_error(f'Texture directory not found: {tex_directory}', title=error_title)
        return
    
    # Get selected objects
    selected = cmds.ls(selection=True, type='transform')
    if not selected:
        show_error('No objects selected. Please select objects to update textures.', title=error_title)
        return
    
    # Get file nodes from selection
    file_nodes = get_file_nodes_from_selection(selected)
    if not file_nodes:
        show_error('No file texture nodes found on selected objects.', title=error_title)
        return
    
    logger.info(f"Processing {len(file_nodes)} file nodes")
    
    # Update each file node
    updated_count = 0
    for node in file_nodes:
        logger.debug(f"Processing node: {node}")
        
        # Parse node name
        parsed = _parse_node_name(node)
        if not parsed:
            continue
        
        shading_engine, texture_type = parsed
        
        # Locate texture file
        filename = locate_texture_file(
            tex_directory,
            asset_name,
            shading_engine,
            texture_type
        )
        if not filename:
            continue
        
        # Update file path (use relative path for portability)
        relative_path = Path('sourceimages') / filename
        try:
            cmds.setAttr(
                f"{node}.fileTextureName",
                str(relative_path),
                type='string'
            )
            _set_texture_colorspace(node, texture_type)
            updated_count += 1
            logger.info(f"Updated {node} with {filename}")
        except Exception as e:
            logger.error(f"Failed to update {node}: {e}")
    
    # Update viewport display settings
    _update_display_colors(selected)
    
    # Enable texture display in viewports
    set_texture_display(enabled=True, log_prefix=log_prefix)
    
    # Report results
    if updated_count > 0:
        logger.info(f"Successfully updated {updated_count} texture nodes")
    else:
        logger.warning("No texture nodes were updated")
