"""Pipeline-agnostic constants for dcc_tools.maya."""

# Color spaces
COLORSPACE_SRGB = "sRGB"
COLORSPACE_RAW = "Raw"

# Texture types
TEXTURE_TYPE_DIFFUSE = "diffuse"
TEXTURE_TYPE_ROUGHNESS = "roughness"
TEXTURE_TYPE_METALNESS = "metalness"
TEXTURE_TYPE_NORMAL = "normal"
TEXTURE_TYPE_HEIGHT = "height"

# Material types
MATERIAL_TYPE_DIELECTRIC = "Dielectric"
MATERIAL_TYPE_METAL = "Metal"
MATERIAL_TYPE_WEAVE = "Weave"

# File patterns
TEXTURE_FILE_PATTERN = r"{asset}_{shader}_{type}\.\d{{4}}\.png"

# JSON keys
SETTINGS_KEY_MATERIALS = "materials"
