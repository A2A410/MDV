# Milkdrop Preset Semantics and Structure

This document provides a comprehensive guide to the structure, semantics, and constraints of Milkdrop presets (.milk files).

## 1. File Structure

A Milkdrop preset is essentially an INI-style file, although it often starts with a `[preset00]` header.

### Sections:
- **Parameters**: Simple `key=value` pairs defining various aspects of the visualization (e.g., `zoom`, `rot`, `decay`).
- **Equations**: Multi-line equations assigned to indexed keys (e.g., `per_frame_1`, `per_pixel_2`).
- **Shaders**: HLSL-style code blocks for the `warp` and `composite` stages.

## 2. Core Parameters

### General
- `fDecay`: The rate at which the previous frame fades out (0.0 to 1.0).
- `fGammaAdj`: Gamma adjustment for the final image.
- `bBrighten`, `bDarken`, `bSolarize`, `bInvert`: Boolean flags for color effects.

### Motion
- `zoom`: The magnification factor (>1.0 zooms in, <1.0 zooms out).
- `rot`: The rotation angle in radians.
- `cx`, `cy`: The center of rotation and zooming (0.0 to 1.0).
- `dx`, `dy`: Horizontal and vertical translation.
- `warp`: The amount of distortion applied to the image.

### Waveform
- `nWaveMode`: The type of waveform to draw (0-7).
- `wave_r`, `wave_g`, `wave_b`, `wave_a`: The color and transparency of the waveform.
- `fWaveScale`: The size of the waveform.

## 3. Equations (Math Engine)

Milkdrop uses a custom expression evaluator for dynamic effects.

### Execution Contexts:
- **Per-Frame Init**: Executed once when the preset is loaded.
- **Per-Frame**: Executed once per rendered frame. Used for updating global variables.
- **Per-Pixel**: Executed for every vertex in the mesh (default 32x24). Used for creating localized motion.

### Built-in Variables:
- `time`: Current time in seconds.
- `fps`: Current frames per second.
- `bass`, `mid`, `treb`: Current audio volume in low, medium, and high frequency ranges.
- `bass_att`, `mid_att`, `treb_att`: Attenuated versions of the above (smoothed).
- `q1` to `q32`: Global variables used to pass data from per-frame to per-pixel/shader code.
- `x`, `y`: (Per-pixel only) Current coordinate in the mesh (0.0 to 1.0).
- `rad`, `ang`: (Per-pixel only) Polar coordinates of the current point.

## 4. Shaders (Milkdrop 2.0+)

Shaders are written in an HLSL-like syntax and transpiled by libprojectM to GLSL.

### Warp Shader (`warp_`):
- Responsible for distorting the previous frame before it is used as the background for the current frame.
- Input: `sampler_main` (previous frame).
- Output: `ret` (modified color).

### Composite Shader (`comp_`):
- The final post-processing step before display.
- Input: `sampler_main` (current rendered frame), `sampler_blur1`, `sampler_blur2`, `sampler_blur3`.
- Output: `ret`.

## 5. Constraints
- **Key Limits**: Equation keys are typically indexed from 1 to 99999.
- **Variable Limits**: Only 32 `q` variables and 8 `t` variables are traditionally supported.
- **Mesh Resolution**: Defaults to 32x24, but can be configured.
- **Shader Versions**: Controlled by `PSVERSION`, `PSVERSION_WARP`, and `PSVERSION_COMP`.
