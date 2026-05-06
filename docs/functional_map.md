# Functional Zone Map - projectM

This document maps the `libprojectM` codebase into functional zones to support the development of a compatibility-first MilkDrop preset system.

## 1. Functional Zones

| Zone | Primary Files | Current Responsibility | Must Stay Unchanged | Missing for Target |
| :--- | :--- | :--- | :--- | :--- |
| **Parser / Import** | `src/libprojectM/MilkdropPreset/PresetFileParser.cpp/hpp` | Parses `.milk` files into a flat key-value map. | Core INI-style parsing logic. | Normalization into a structured IR. |
| **IR / Data Model** | `src/libprojectM/MilkdropPreset/PresetState.cpp/hpp` | Holds live state for rendering (variables, code, shaders). | Render-time state management. | Standalone, serializable IR definition. |
| **Validation** | `src/libprojectM/MilkdropPreset/PresetFileParser.cpp` | Basic file/value existence checks. | Existing error handling. | Deep semantic/compatibility validation. |
| **Rendering** | `src/libprojectM/Renderer/`, `src/libprojectM/MilkdropPreset/` | Executes preset logic and renders via OpenGL. | All rendering logic and shaders. | N/A (preserved). |
| **Tests** | `tests/libprojectM/`, `presets/tests/` | Unit tests and sample presets. | Existing test cases. | IR-specific validation tests. |
| **Entry Points** | `src/libprojectM/ProjectM.cpp`, `ProjectMCWrapper.cpp` | Public API for loading and running presets. | API surface. | N/A. |

## 2. Target Deliverable Gap Analysis
To achieve a **MilkDrop preset importer with validated IR export**, the following are required:
1.  **PresetIR Schema**: A structured representation of a MilkDrop preset, decoupled from the live renderer state.
2.  **Normalization Logic**: Logic to map raw `PresetFileParser` outputs to the `PresetIR` structure.
3.  **Semantic Validator**: A component to verify `PresetIR` against MilkDrop compatibility rules and report warnings/errors.
4.  **IR Exporter**: A mechanism to serialize the validated IR (e.g., to JSON).

## 3. Insertion Point
The next stage (**IR Definition**) will introduce:
- `src/libprojectM/MilkdropPreset/PresetIR.hpp`: To define the IR data structures.
- `src/libprojectM/MilkdropPreset/PresetNormalizer.hpp/cpp`: To handle the transformation from raw map to IR.
- `src/libprojectM/MilkdropPreset/PresetValidator.hpp/cpp`: To handle compatibility and semantic checks.
