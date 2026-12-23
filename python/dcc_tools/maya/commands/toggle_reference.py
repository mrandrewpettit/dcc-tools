"""Reference management utilities for Maya."""
import os
from typing import Optional

import maya.cmds as cmds


def find_reference_file(file_path: str) -> Optional[str]:
    """Find the reference filename in the scene matching file_path.
    
    Args:
        file_path: Path to the Maya file
    
    Returns:
        The scene's reference filename (as Maya stores it), or None if not referenced
    """
    normalized_path = os.path.normpath(file_path)
    for ref_node in cmds.ls(type="reference"):
        try:
            ref_file = cmds.referenceQuery(ref_node, filename=True)
        except RuntimeError:
            # Some reference nodes might not have file paths
            continue
        if os.path.normpath(ref_file) == normalized_path:
            return ref_file
    return None


def is_referenced(file_path: str) -> bool:
    """Check if a file is currently referenced in the scene."""
    return find_reference_file(file_path) is not None


def toggle_reference(file_path: str, namespace: str, log_prefix: str = '[dcc_tools]') -> bool:
    """Toggle a Maya reference file on/off.
    
    If the reference exists, it will be removed.
    If it doesn't exist, it will be added.
    
    Args:
        file_path: Path to the Maya file to reference
        namespace: Namespace to use for the reference
        log_prefix: Prefix for log messages
    
    Returns:
        True if reference was toggled successfully
    """
    ref_file = find_reference_file(file_path)
    if ref_file:
        cmds.file(ref_file, removeReference=True)
        print(f"{log_prefix} Removed reference: {file_path}")
        return True
    
    try:
        cmds.file(
            file_path,
            reference=True,
            type="mayaAscii",
            ignoreVersion=True,
            namespace=namespace
        )
        print(f"{log_prefix} Referenced file: {file_path}")
        return True
    except Exception as e:
        print(f"{log_prefix} Error referencing file {file_path}: {e}")
        return False
