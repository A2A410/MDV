import os
import subprocess
import sys

def run_tests():
    # Use paths relative to this script's location
    script_dir = os.path.dirname(os.path.abspath(__file__))
    preset_dir = os.path.abspath(os.path.join(script_dir, "..", "presets", "tests"))
    lib_path = os.path.abspath(os.path.join(script_dir, "..", "build", "src/libprojectM/libprojectM-4.so"))
    audio_path = os.path.join(script_dir, "test_audio.raw")
    results_dir = os.path.join(script_dir, "test_results")

    os.makedirs(results_dir, exist_ok=True)

    if not os.path.exists(audio_path):
        print("Generating test audio...")
        subprocess.run(["python3", os.path.join(script_dir, "audio_sim.py"), "--duration", "1.0", "--output", audio_path])

    if not os.path.exists(preset_dir):
        print(f"Error: Preset directory not found at {preset_dir}")
        return

    presets = [f for f in os.listdir(preset_dir) if f.endswith(".milk")]
    presets.sort()

    print(f"Found {len(presets)} presets to test.")

    summary = []

    for preset in presets:
        preset_path = os.path.join(preset_dir, preset)
        print(f"\nTesting {preset}...")

        # Validate
        val_proc = subprocess.run(["python3", os.path.join(script_dir, "validator.py"), preset_path], capture_output=True, text=True)
        valid = "SUCCESS" in val_proc.stdout

        # Rasterize
        output_image = os.path.join(results_dir, preset.replace(".milk", ".png"))
        rast_cmd = [
            "xvfb-run", "-s", "-screen 0 800x600x24",
            "python3", os.path.join(script_dir, "rasterizer.py"),
            lib_path, preset_path, audio_path, output_image
        ]
        rast_proc = subprocess.run(rast_cmd, capture_output=True, text=True)
        rast_success = os.path.exists(output_image)

        summary.append({
            "preset": preset,
            "valid": valid,
            "rasterized": rast_success
        })

        print(f"  Validator: {'OK' if valid else 'FAILED'}")
        print(f"  Rasterizer: {'OK' if rast_success else 'FAILED'}")

    print("\n--- Test Summary ---")
    print(f"{'Preset':<40} | {'Valid':<6} | {'Raster':<6}")
    print("-" * 58)
    for s in summary:
        print(f"{s['preset']:<40} | {'YES' if s['valid'] else 'NO':<6} | {'YES' if s['rasterized'] else 'NO':<6}")

    with open(os.path.join(results_dir, "summary.txt"), "w") as f:
        f.write("Test Summary\n")
        f.write(f"{'Preset':<40} | {'Valid':<6} | {'Raster':<6}\n")
        f.write("-" * 58 + "\n")
        for s in summary:
            f.write(f"{s['preset']:<40} | {'YES' if s['valid'] else 'NO':<6} | {'YES' if s['rasterized'] else 'NO':<6}\n")

if __name__ == "__main__":
    run_tests()
