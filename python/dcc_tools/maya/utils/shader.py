"""Shader network creation utilities for Arnold materials."""
from typing import Tuple

import maya.cmds as cmds

from ..constants import MATERIAL_TYPE_METAL, MATERIAL_TYPE_WEAVE


def create_file_node(mat_name: str, texture_type: str, place_tex: str) -> str:
    """Create a file texture node with standard connections.
    
    Args:
        mat_name: Material name for naming the node
        texture_type: Type of texture (Diffuse, Roughness, etc.)
        place_tex: Name of the place2dTexture node to connect
    
    Returns:
        Name of the created file node
    """
    file_node = cmds.shadingNode(
        'file',
        name=f'{mat_name}_{texture_type}_GEN_FLE',
        isColorManaged=True,
        asTexture=True
    )

    # Connect all place2dTexture attributes
    connections = [
        ('coverage', 'coverage'),
        ('translateFrame', 'translateFrame'),
        ('rotateFrame', 'rotateFrame'),
        ('mirrorU', 'mirrorU'),
        ('mirrorV', 'mirrorV'),
        ('stagger', 'stagger'),
        ('wrapU', 'wrapU'),
        ('wrapV', 'wrapV'),
        ('repeatUV', 'repeatUV'),
        ('offset', 'offset'),
        ('rotateUV', 'rotateUV'),
        ('noiseUV', 'noiseUV'),
        ('vertexUvOne', 'vertexUvOne'),
        ('vertexUvTwo', 'vertexUvTwo'),
        ('vertexUvThree', 'vertexUvThree'),
        ('vertexCameraOne', 'vertexCameraOne'),
        ('outUV', 'uv'),
        ('outUvFilterSize', 'uvFilterSize'),
    ]
    
    for src_attr, dst_attr in connections:
        cmds.connectAttr(f'{place_tex}.{src_attr}', f'{file_node}.{dst_attr}')

    return file_node


def create_arnold_surface_shader(shading_engine: str, mat_name: str) -> str:
    """Create an Arnold Standard Surface shader.
    
    Args:
        shading_engine: Name of the shading engine to connect to
        mat_name: Material name for naming the shader
    
    Returns:
        Name of the created aiStandardSurface node
    """
    ai_surface = cmds.shadingNode(
        'aiStandardSurface',
        name=f'{mat_name}_ARN_MTL',
        asShader=True
    )
    
    # Connect to shading engine
    cmds.connectAttr(f'{ai_surface}.outColor', f'{shading_engine}.surfaceShader')
    cmds.connectAttr(f'{ai_surface}.outColor', f'{shading_engine}.aiSurfaceShader')

    return ai_surface


def setup_base_color(mat_name: str, place_tex: str) -> str:
    """Create base color/diffuse texture setup.
    
    Args:
        mat_name: Material name
        place_tex: Name of the place2dTexture node
    
    Returns:
        Name of the color correct node
    """
    diffuse_file = create_file_node(mat_name, 'Diffuse', place_tex)
    
    color_correct = cmds.shadingNode(
        'colorCorrect',
        name=f'{mat_name}_Diffuse_GEN_CC',
        asUtility=True
    )
    
    cmds.connectAttr(f'{diffuse_file}.outColor', f'{color_correct}.inColor')
    
    return color_correct


def setup_roughness(mat_name: str, place_tex: str) -> str:
    """Create roughness texture setup.
    
    Args:
        mat_name: Material name
        place_tex: Name of the place2dTexture node
    
    Returns:
        Name of the remap value node
    """
    roughness_file = create_file_node(mat_name, 'Roughness', place_tex)
    
    remap_value = cmds.shadingNode(
        'remapValue',
        name=f'{mat_name}_Roughness_GEN_RMP',
        asUtility=True
    )
    
    cmds.connectAttr(f'{roughness_file}.outAlpha', f'{remap_value}.inputValue')
    cmds.setAttr(f'{roughness_file}.alphaIsLuminance', 1)
    
    return remap_value


def setup_normal_and_displacement(mat_name: str, place_tex: str) -> Tuple[str, str]:
    """Create normal map and displacement setup.
    
    Args:
        mat_name: Material name
        place_tex: Name of the place2dTexture node
    
    Returns:
        Tuple of (aiNormalMap node, displacementShader node)
    """
    height_file = create_file_node(mat_name, 'Height', place_tex)
    normal_file = create_file_node(mat_name, 'Normal', place_tex)
    
    ai_normal = cmds.shadingNode(
        'aiNormalMap',
        name=f'{mat_name}_normal_ARN_NRM',
        asUtility=True
    )
    
    displacement = cmds.shadingNode(
        'displacementShader',
        name=f'{mat_name}_Displacement_GEN_DSP',
        asUtility=True
    )
    cmds.setAttr(f'{displacement}.aiDisplacementZeroValue', 0.5)
    
    cmds.connectAttr(f'{normal_file}.outColor', f'{ai_normal}.input')
    cmds.connectAttr(f'{height_file}.outAlpha', f'{displacement}.displacement')
    cmds.setAttr(f'{height_file}.alphaIsLuminance', 1)
    
    return ai_normal, displacement


def setup_metalness(mat_name: str, place_tex: str) -> str:
    """Create metalness texture setup.
    
    Args:
        mat_name: Material name
        place_tex: Name of the place2dTexture node
    
    Returns:
        Name of the metalness file node
    """
    metal_file = create_file_node(mat_name, 'Metalness', place_tex)
    cmds.setAttr(f'{metal_file}.alphaIsLuminance', 1)
    return metal_file


def create_arnold_material_network(
    shading_engine: str,
    mat_name: str,
    mat_type: str
) -> str:
    """Create complete Arnold material network with texture nodes.
    
    Args:
        shading_engine: Name of the shading engine
        mat_name: Material name
        mat_type: Material type ('Dielectric' or 'Metal')
    
    Returns:
        Name of the aiStandardSurface shader
    """
    # Create main shader
    ai_surface = create_arnold_surface_shader(shading_engine, mat_name)
    
    # Create place2dTexture for all file nodes
    place_tex = cmds.shadingNode(
        'place2dTexture',
        name=f'{mat_name}_Manifold_GEN_P2T',
        asUtility=True
    )
    
    # Setup base color
    diffuse_node = setup_base_color(mat_name, place_tex)
    cmds.connectAttr(f'{diffuse_node}.outColor', f'{ai_surface}.baseColor')
    
    # Setup roughness
    roughness_node = setup_roughness(mat_name, place_tex)
    cmds.connectAttr(f'{roughness_node}.outValue', f'{ai_surface}.specularRoughness')
    
    # Setup normal and displacement
    normal_node, displacement_node = setup_normal_and_displacement(mat_name, place_tex)
    cmds.connectAttr(f'{normal_node}.outValue', f'{ai_surface}.normalCamera')
    cmds.connectAttr(f'{displacement_node}.displacement', f'{shading_engine}.displacementShader')
    
    # Setup metalness if needed
    if mat_type.lower() == MATERIAL_TYPE_METAL.lower():
        metal_node = setup_metalness(mat_name, place_tex)
        cmds.connectAttr(f'{metal_node}.outAlpha', f'{ai_surface}.metalness')
    elif mat_type.lower() == MATERIAL_TYPE_WEAVE.lower():
        # Create weave file nodes
        place_tex_weave = cmds.shadingNode(
            'place2dTexture',
            name=f'{mat_name}_WeaveManifold_GEN_P2T',
            asUtility=True
        )
        weave_ao_file = create_file_node(mat_name, 'WeaveAO', place_tex_weave)
        weave_normal_file = create_file_node(mat_name, 'WeaveNormal', place_tex_weave)
        weave_weft_warp_file = create_file_node(mat_name, 'WeaveWeftWarp', place_tex_weave)

        cmds.setAttr(f'{weave_ao_file}.alphaIsLuminance', 1)
        cmds.setAttr(f'{weave_weft_warp_file}.alphaIsLuminance', 1)
    
        # Create and set weft warp color
        weft_color_correct = cmds.shadingNode(
            'colorCorrect',
            name=f'{mat_name}_WeaveWeft_GEN_CC',
            asUtility=True
        )
        warp_color_correct = cmds.shadingNode(
            'colorCorrect',
            name=f'{mat_name}_WeaveWarp_GEN_CC',
            asUtility=True
        )
        weft_warp_blend_color = cmds.shadingNode(
            'blendColors',
            name=f'{mat_name}_WeaveWeftWarp_GEN_BLC',
            asUtility=True
        )

        cmds.setAttr(f'{weft_color_correct}.satGain', 1.2)
        cmds.setAttr(f'{weft_color_correct}.valGain', 0.8)
        cmds.setAttr(f'{warp_color_correct}.satGain', 0.8)
        cmds.setAttr(f'{warp_color_correct}.valGain', 1.2)

        cmds.connectAttr(f'{diffuse_node}.outColor', f'{weft_color_correct}.inColor')
        cmds.connectAttr(f'{diffuse_node}.outColor', f'{warp_color_correct}.inColor')
        cmds.connectAttr(f'{weft_color_correct}.outColor', f'{weft_warp_blend_color}.color1')
        cmds.connectAttr(f'{warp_color_correct}.outColor', f'{weft_warp_blend_color}.color2')
        cmds.connectAttr(f'{weave_weft_warp_file}.outAlpha', f'{weft_warp_blend_color}.blender')

        # Set weave ao influence
        ao_multiplyDivide = cmds.shadingNode(
            'multiplyDivide',
            name=f'{mat_name}_WeaveAO_GEN_MLD',
            asUtility=True
        )
        cmds.connectAttr(f'{weft_warp_blend_color}.output', f'{ao_multiplyDivide}.input1')
        cmds.connectAttr(f'{weave_ao_file}.outColor', f'{ao_multiplyDivide}.input2')
        cmds.connectAttr(f'{ao_multiplyDivide}.output', f'{ai_surface}.baseColor', force=True)

        sheen_color_correct = cmds.shadingNode(
            'colorCorrect',
            name=f'{mat_name}_SheenColor_GEN_CC',
            asUtility=True
        )
        cmds.setAttr(f'{sheen_color_correct}.colClamp', 1)
        cmds.connectAttr(f'{ao_multiplyDivide}.output', f'{sheen_color_correct}.inColor')
        cmds.connectAttr(f'{sheen_color_correct}.outColor', f'{ai_surface}.sheenColor')

        sss_color_correct = cmds.shadingNode(
            'colorCorrect',
            name=f'{mat_name}_SubsurfaceColor_GEN_CC',
            asUtility=True
        )
        cmds.setAttr(f'{sss_color_correct}.colClamp', 1)
        cmds.connectAttr(f'{ao_multiplyDivide}.output', f'{sss_color_correct}.inColor')
        cmds.connectAttr(f'{sss_color_correct}.outColor', f'{ai_surface}.subsurfaceColor')

        # Set sheen shaders
        place_tex_fuzz = cmds.shadingNode(
            'place2dTexture',
            name=f'{mat_name}_FuzzManifold_GEN_P2T',
            asUtility=True
        )
        weave_fuzz_file = create_file_node(mat_name, 'Fuzz', place_tex_fuzz)
        fuzz_remap_value = cmds.shadingNode(
            'remapValue',
            name=f'{mat_name}_Fuzz_GEN_RMP',
            asUtility=True
        )
        cmds.setAttr(f'{weave_fuzz_file}.alphaIsLuminance', 1)
        cmds.setAttr(f'{fuzz_remap_value}.inputMax', 0.5)
        cmds.setAttr(f'{fuzz_remap_value}.outputMin', 0.25)

        cmds.connectAttr(f'{weave_fuzz_file}.outAlpha', f'{fuzz_remap_value}.inputValue')
        cmds.connectAttr(f'{fuzz_remap_value}.outValue', f'{ai_surface}.sheen')
        
        # Set weave normal influence
        
        weave_normal = cmds.shadingNode(
            'aiNormalMap',
            name=f'{mat_name}_WeaveNormal_ARN_NRM',
            asUtility=True
        )
        cmds.connectAttr(f'{weave_normal_file}.outColor', f'{weave_normal}.input')
        cmds.connectAttr(f'{normal_node}.outValue', f'{weave_normal}.normal')
        cmds.connectAttr(f'{weave_normal}.outValue', f'{ai_surface}.normalCamera', force=True)

    
    return ai_surface
