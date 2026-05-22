# AI Guide for Generating Milkdrop Presets

This guide is designed to help AI agents generate valid and visually appealing Milkdrop presets (.milk files) for libprojectM.

## 1. Quick Start Template
Every preset should start with `[preset00]` and include basic motion parameters.

```ini
[preset00]
fDecay=0.98
zoom=1.02
warp=0.1
wave_mode=0
wave_r=1.0
wave_g=1.0
wave_b=1.0
```

## 2. Dynamic Motion (Per-Frame Equations)
To make the preset react to music, use `per_frame` equations to modify variables or set `q` variables.

```ini
per_frame_1=zoom = 1.0 + 0.05 * bass;
per_frame_2=rot = 0.1 * sin(time);
per_frame_3=q1 = bass_att;
```

## 3. Localized Effects (Per-Pixel Equations)
Use `per_pixel` for effects that depend on the position on the screen.

```ini
per_pixel_1=zoom = zoom + 0.1 * rad * q1;
per_pixel_2=rot = rot + 0.05 * ang;
```

## 4. Shaders (Version 2.0+)
Always specify the shader version. Use HLSL syntax.

```ini
MILKDROP_PRESET_VERSION=201
PSVERSION=2
warp_1=`shader_body {
warp_2=`    ret = tex2D(sampler_main, uv).xyz;
warp_3=`    ret -= 0.004;
warp_4=`}
```

## 5. Tips for AI Generation
- **Audio Sensitivity**: Use `bass_att`, `mid_att`, and `treb_att` for smoother transitions than raw `bass`, `mid`, `treb`.
- **Normalization**: Most parameters (r, g, b, x, y, uv) are in the range 0.0 to 1.0.
- **Constraints**:
    - Stick to `q1`-`q32` for passing data to shaders.
    - Keep equations simple; the evaluator supports standard math functions (`sin`, `cos`, `tan`, `log`, `pow`, `sqrt`, `abs`).
    - Use backticks (`` ` ``) at the beginning of each shader line.
- **Creativity**: Combine `rad` (radius) and `ang` (angle) for interesting geometric transformations in `per_pixel` code.
