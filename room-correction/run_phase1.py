import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import matplotlib.pyplot as plt

from analyzer.capture import generate_log_sweep, play_and_record, save_measurement
from analyzer.deconvolution import deconvolve_sweep, compute_frequency_response
from analyzer.plots import plot_frequency_response


SAMPLE_RATE = 48000
SWEEP_DURATION = 5.0
F_START = 20.0
F_END = 20000.0
MEASUREMENTS_DIR = Path("measurements")


def run() -> None:
    print("Generating logarithmic sweep...")
    sweep, _ = generate_log_sweep(
        duration=SWEEP_DURATION,
        f_start=F_START,
        f_end=F_END,
        sample_rate=SAMPLE_RATE,
    )

    print("Playing sweep and recording simultaneously...")
    print("  → Make sure your microphone is positioned in the listening position.")
    recording = play_and_record(sweep, sample_rate=SAMPLE_RATE)

    save_measurement(recording, SAMPLE_RATE, MEASUREMENTS_DIR / "recording_raw.npz")
    print(f"  → Raw recording saved to {MEASUREMENTS_DIR / 'recording_raw.npz'}")

    print("Deconvolving recording to extract impulse response...")
    impulse_response = deconvolve_sweep(recording, sweep, sample_rate=SAMPLE_RATE)

    save_measurement(
        impulse_response, SAMPLE_RATE, MEASUREMENTS_DIR / "impulse_response.npz"
    )
    print(f"  → Impulse response saved to {MEASUREMENTS_DIR / 'impulse_response.npz'}")

    print("Computing and plotting frequency response...")
    freqs, magnitude_db = compute_frequency_response(impulse_response, SAMPLE_RATE)

    fig = plot_frequency_response(
        freqs,
        magnitude_db,
        title="Room Frequency Response (raw measurement)",
    )
    output_path = MEASUREMENTS_DIR / "frequency_response.png"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path, dpi=150)
    print(f"  → Plot saved to {output_path}")
    plt.show()
    print("Phase 1 complete.")


if __name__ == "__main__":
    run()
