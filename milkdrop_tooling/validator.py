import sys
import os
import re

class MilkdropValidator:
    def __init__(self):
        # Known parameters from PresetState.cpp
        self.known_params = {
            "fdecay", "fgammaadj", "fvideoechozoom", "fvideoechoalpha", "nvideoechoorientation",
            "bredbluestereo", "bbrighten", "bdarken", "bsolarize", "binvert", "fshader",
            "b1n", "b2n", "b3n", "b1x", "b2x", "b3x", "b1ed",
            "nwavemode", "badditivewaves", "bwavedots", "bwavethick", "bmodwavealphabyvolume",
            "bmaximizewavecolor", "fwavealpha", "fwavescale", "fwavesmoothing", "fwaveparam",
            "fmodwavealphastart", "fmodwavealphaend", "wave_r", "wave_g", "wave_b", "wave_x", "wave_y",
            "nmotionvectorsx", "nmotionvectorsy", "mv_dx", "mv_dy", "mv_l", "mv_r", "mv_g", "mv_b",
            "bmotionvectorson", "mv_a", "zoom", "rot", "cx", "cy", "dx", "dy", "warp", "sx", "sy",
            "btexwrap", "bdarkencenter", "fwarpanimspeed", "fwarpscale", "fzoomexponent",
            "ob_size", "ob_r", "ob_g", "ob_b", "ob_a", "ib_size", "ib_r", "ib_g", "ib_b", "ib_a",
            "milkdrop_preset_version", "psversion", "psversion_warp", "psversion_comp",
            "bbrighten", "bdarken", "bsolarize", "binvert" # Support both variants just in case
        }
        # Add actual keys from PresetState.cpp
        extra_keys = {
            "bbrighten", "bdarken", "bsolarize", "binvert", "btexwrap", "bdarkencenter",
            "badditivewaves", "bwavedots", "bwavethick", "bmodwavealphabyvolume",
            "bmaximizewavecolor", "bmotionvectorson", "bredbluestereo"
        }
        self.known_params.update([k.lower() for k in extra_keys])
        self.known_params.update([
            "brighten", "darken", "solarize", "invert", "texwrap", "darkencenter",
            "additivewaves", "wavedots", "wavethick", "modwavealphabyvolume",
            "maximizewavecolor", "motionvectorson", "redbluestereo"
        ])

        self.code_prefixes = {
            "per_frame_", "per_pixel_", "per_frame_init_",
            "wave_0_", "wave_1_", "wave_2_", "wave_3_",
            "shape_0_", "shape_1_", "shape_2_", "shape_3_",
            "warp_", "comp_"
        }

    def validate(self, filepath):
        if not os.path.exists(filepath):
            return False, f"File {filepath} not found."

        errors = []
        warnings = []
        found_params = {}

        try:
            with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                lines = f.readlines()
        except Exception as e:
            return False, f"Error reading file: {e}"

        for i, line in enumerate(lines):
            line = line.strip()
            if not line or line.startswith("["):
                continue

            # Milkdrop parser in libprojectM uses ' ' or '=' as delimiter
            match = re.match(r"^([a-zA-Z0-9_]+)[ =](.*)$", line)
            if match:
                key = match.group(1).lower()
                value = match.group(2)

                is_code = False
                for prefix in self.code_prefixes:
                    if key.startswith(prefix):
                        is_code = True
                        break

                if not is_code and key not in self.known_params:
                    warnings.append(f"Line {i+1}: Unknown parameter '{key}'")

                found_params[key] = value
            else:
                if "=" in line:
                    warnings.append(f"Line {i+1}: Could not parse line: {line}")

        # Version checks
        version = int(found_params.get("milkdrop_preset_version", 100))
        if version >= 200:
            if "psversion" not in found_params and "psversion_warp" not in found_params:
                errors.append("Milkdrop 2.0+ presets should specify PSVERSION or PSVERSION_WARP/COMP")

        if not found_params:
            errors.append("No valid Milkdrop parameters found in file.")

        return len(errors) == 0, {"errors": errors, "warnings": warnings, "params_count": len(found_params)}

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 validator.py <preset.milk>")
        sys.exit(1)

    validator = MilkdropValidator()
    success, result = validator.validate(sys.argv[1])

    if success:
        print(f"Validation SUCCESS for {sys.argv[1]}")
    else:
        print(f"Validation FAILED for {sys.argv[1]}")

    if isinstance(result, dict):
        for err in result["errors"]:
            print(f"ERROR: {err}")
        for warn in result["warnings"]:
            print(f"WARNING: {warn}")
        print(f"Parameters found: {result['params_count']}")
    else:
        print(result)
