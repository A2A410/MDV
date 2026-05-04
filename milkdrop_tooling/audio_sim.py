import numpy as np
import sys
import argparse

def generate_audio(duration, sample_rate, bass_freq=60, mid_freq=1000, treble_freq=8000,
                   bass_amp=0.5, mid_amp=0.3, treble_amp=0.2, output_file="audio_sim.raw"):

    t = np.linspace(0, duration, int(sample_rate * duration), endpoint=False)

    # Generate tones
    bass = bass_amp * np.sin(2 * np.pi * bass_freq * t)
    mid = mid_amp * np.sin(2 * np.pi * mid_freq * t)
    treble = treble_amp * np.sin(2 * np.pi * treble_freq * t)

    # Mix and add some noise
    mix = bass + mid + treble
    noise = np.random.normal(0, 0.05, mix.shape)
    mix += noise

    # Normalize to -1.0 to 1.0 range
    max_val = np.max(np.abs(mix))
    if max_val > 0:
        mix = mix / max_val

    # Convert to 16-bit PCM
    pcm_data = (mix * 32767).astype(np.int16)

    with open(output_file, 'wb') as f:
        f.write(pcm_data.tobytes())

    print(f"Generated {duration}s of audio at {sample_rate}Hz to {output_file}")
    print(f"Size: {len(pcm_data.tobytes())} bytes")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Simulate audio artifacts for Milkdrop visualization.")
    parser.add_argument("--duration", type=float, default=5.0, help="Duration in seconds")
    parser.add_argument("--rate", type=int, default=44100, help="Sample rate in Hz")
    parser.add_argument("--output", type=str, default="audio_sim.raw", help="Output file")
    parser.add_argument("--bass", type=float, default=60, help="Bass frequency")
    parser.add_argument("--mid", type=float, default=1000, help="Mid frequency")
    parser.add_argument("--treble", type=float, default=8000, help="Treble frequency")

    args = parser.parse_args()

    generate_audio(args.duration, args.rate,
                   args.bass, args.mid, args.treble,
                   output_file=args.output)
