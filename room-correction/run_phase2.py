import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from analyzer.capture import generate_log_sweep, play_and_record, save_measurement
from analyzer.deconvolution import deconvolve_sweep, compute_frequency_response
from analyzer.ir_analysis import apply_time_window, split_minimum_excess_phase
from analyzer.filter_design import (
    smooth_octave_bands,
    build_target_curve,
    design_fir_correction_filter,
    apply_fir_filter,
    save_fir_filter,
)
from analyzer.plots import plot_frequency_response, plot_before_after, plot_impulse_response


SAMPLE_RATE = 48000
SWEEP_DURATION = 5.0
F_START = 20.0
F_END = 20000.0
NUM_TAPS = 4095
TARGET_STYLE = "flat"
MEASUREMENTS_DIR = Path("measurements")
FILTERS_DIR = Path("filters")


def load_or_measure() -> np.ndarray:
    saved_ir = MEASUREMENTS_DIR / "impulse_response.npz"
    if saved_ir.exists():
        print(f"Loading existing impulse response from {saved_ir}")
        data = np.load(saved_ir)
        return data["signal"]

    print("No saved measurement found. Running full measurement now...")
    sweep, _ = generate_log_sweep(
        duration=SWEEP_DURATION,
        f_start=F_START,
        f_end=F_END,
        sample_rate=SAMPLE_RATE,
    )
    recording = play_and_record(sweep, sample_rate=SAMPLE_RATE)
    save_measurement(recording, SAMPLE_RATE, MEASUREMENTS_DIR / "recording_raw.npz")
    ir = deconvolve_sweep(recording, sweep, sample_rate=SAMPLE_RATE)
    save_measurement(ir, SAMPLE_RATE, saved_ir)
    return ir


def run() -> None:
    ir_raw = load_or_measure()

    print("Applying time window to impulse response...")
    ir_windowed = apply_time_window(ir_raw, sample_rate=SAMPLE_RATE, window_ms=80.0)

    print("Splitting into minimum-phase and excess-phase components...")
    ir_min_phase, ir_excess_phase = split_minimum_excess_phase(ir_windowed)
    save_measurement(ir_min_phase, SAMPLE_RATE, MEASUREMENTS_DIR / "ir_min_phase.npz")

    fig_ir = plot_impulse_response(ir_windowed, SAMPLE_RATE, title="Windowed Impulse Response")
    fig_ir.savefig(MEASUREMENTS_DIR / "impulse_response.png", dpi=150)
    print(f"  → Impulse response plot saved to {MEASUREMENTS_DIR / 'impulse_response.png'}")

    print("Computing frequency response of minimum-phase IR...")
    freqs, magnitude_db = compute_frequency_response(ir_min_phase, SAMPLE_RATE)

    print(f"Smoothing with 1/6-octave bands...")
    magnitude_smoothed = smooth_octave_bands(freqs, magnitude_db, octaves=1 / 6)

    print(f"Building target curve (style: {TARGET_STYLE})...")
    target_db = build_target_curve(freqs, style=TARGET_STYLE)

    print(f"Designing FIR correction filter ({NUM_TAPS} taps)...")
    fir = design_fir_correction_filter(
        freqs,
        magnitude_smoothed,
        sample_rate=SAMPLE_RATE,
        num_taps=NUM_TAPS,
        target_db=target_db,
        f_min=F_START,
        f_max=F_END,
    )
    save_fir_filter(fir, SAMPLE_RATE, FILTERS_DIR / "correction_filter.npz")
    print(f"  → FIR filter saved to {FILTERS_DIR / 'correction_filter.npz'}")

    print("Computing corrected frequency response...")
    ir_corrected = apply_fir_filter(ir_min_phase, fir)
    freqs_corr, magnitude_corrected_db = compute_frequency_response(ir_corrected, SAMPLE_RATE)

    fig_ba = plot_before_after(freqs, magnitude_smoothed, magnitude_corrected_db)
    fig_ba.savefig(MEASUREMENTS_DIR / "before_after.png", dpi=150)
    print(f"  → Before/after plot saved to {MEASUREMENTS_DIR / 'before_after.png'}")

    fig_raw = plot_frequency_response(
        freqs, magnitude_db, title="Room Frequency Response (smoothed 1/6 oct)"
    )
    fig_raw.savefig(MEASUREMENTS_DIR / "frequency_response_smoothed.png", dpi=150)

    print("\nPhase 2 complete.")
    print(f"  Impulse response : {MEASUREMENTS_DIR / 'impulse_response.png'}")
    print(f"  Before/after     : {MEASUREMENTS_DIR / 'before_after.png'}")
    print(f"  FIR filter       : {FILTERS_DIR / 'correction_filter.npz'}")


if __name__ == "__main__":
    run()
