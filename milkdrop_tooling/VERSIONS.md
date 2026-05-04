# Milkdrop Visualization Versions

This document outlines the versions of Milkdrop visualizations and their key features, as supported by libprojectM.

## Milkdrop 1.x (Version Pin: 100)
- **Key Features**: Based entirely on fixed-function pipelines and mathematical equations for per-frame and per-pixel math.
- **Equations**:
    - `per_frame`: Equations run once per frame.
    - `per_pixel`: Equations run for every vertex in the mesh.
- **Limitations**: No custom pixel shaders.

## Milkdrop 2.0 (Version Pin: 200)
- **Key Features**: Introduced HLSL-like pixel shaders for more complex visual effects.
- **Shaders**:
    - `warp`: Applied before the main rendering to distort the previous frame.
    - `comp` (Composite): Applied as a post-processing step for the final image.
- **PSVERSION**: Single version variable for both shaders.

## Milkdrop 2.2+ (Version Pin: 201+)
- **Key Features**: Support for separate shader versions for warp and composite shaders.
- **Variables**:
    - `PSVERSION_WARP`
    - `PSVERSION_COMP`
- **Expanded Customization**: Increased limits for custom shapes and waveforms.

## Latest / libprojectM 4.x
- **Key Features**: Full compatibility with Milkdrop 2.x, optimized for modern OpenGL/GLES.
- **Improvements**: Better shader transpilation (HLSL to GLSL), improved beat detection, and cross-platform support.
