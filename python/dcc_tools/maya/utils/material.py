"""Material utility functions for Maya."""
import maya.cmds as cmds


def create_shading_engine(mat_name: str, log_prefix: str = '[dcc_tools]') -> str:
    """Create a shading engine for the material.
    
    Args:
        mat_name: Name for the shading engine
        log_prefix: Prefix for log messages
    
    Returns:
        Name of the created shading engine
    """
    shading_group = cmds.sets(
        renderable=True,
        noSurfaceShader=True,
        empty=True,
        name=mat_name  # Substance Painter uses shading engine name as texture set name
    )

    print(f'{log_prefix} Successfully created "{mat_name}" shading engine')
    return shading_group
