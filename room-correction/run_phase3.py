import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import numpy as np

from analyzer.capture import generate_log_sweep, play_and_record, save_measurement
from analyzer.deconvolution import deconvolve_sweep, compute_frequency_response
from analyzer.ir_analysis import apply_time_window, split_minimum_excess_phase
from analyzer.filter_design import (
    smooth_octave_bands,
    build_target_curve,
    design_fir_correction_filter,
    save_fir_filter,
)
from analyzer.export_camilladsp import export


SAMPLE_RATE = 48000
SWEEP_DURATION = 5.0
F_START = 20.0
F_END = 20000.0
NUM_TAPS = 4095
TARGET_STYLE = "flat"
CHANNELS = 2
CHUNK_SIZE = 1024
MEASUREMENTS_DIR = Path("measurements")
FILTERS_DIR = Path("filters")
RUNTIME_DIR = Path("runtime")


def load_or_measure() -> np.ndarray:
    saved_ir = MEASUREMENTS_DIR / "impulse_response.npz"
    if saved_ir.exists():
        print(f"Loading existing impulse response from {saved_ir}")
        return np.load(saved_ir)["signal"]

    print("No saved measurement found. Running full measurement...")
    sweep, _ = generate_log_sweep(
        duration=SWEEP_DURATION, f_start=F_START, f_end=F_END, sample_rate=SAMPLE_RATE
    )
    recording = play_and_record(sweep, sample_rate=SAMPLE_RATE)
    save_measurement(recording, SAMPLE_RATE, MEASUREMENTS_DIR / "recording_raw.npz")
    ir = deconvolve_sweep(recording, sweep, sample_rate=SAMPLE_RATE)
    save_measurement(ir, SAMPLE_RATE, saved_ir)
    return ir


def load_or_design_filter(freqs: np.ndarray, magnitude_db: np.ndarray) -> np.ndarray:
    saved_filter = FILTERS_DIR / "correction_filter.npz"
    if saved_filter.exists():
        print(f"Loading existing FIR filter from {saved_filter}")
        return np.load(saved_filter)["coefficients"]

    print(f"Designing FIR correction filter ({NUM_TAPS} taps)...")
    mag_smooth = smooth_octave_bands(freqs, magnitude_db, octaves=1 / 6)
    target = build_target_curve(freqs, style=TARGET_STYLE)
    fir = design_fir_correction_filter(
        freqs, mag_smooth, SAMPLE_RATE, NUM_TAPS, target, F_START, F_END
    )
    save_fir_filter(fir, SAMPLE_RATE, saved_filter)
    return fir


def run() -> None:
    ir_raw = load_or_measure()

    ir_windowed = apply_time_window(ir_raw, sample_rate=SAMPLE_RATE)
    ir_min, _ = split_minimum_excess_phase(ir_windowed)

    freqs, magnitude_db = compute_frequency_response(ir_min, SAMPLE_RATE)
    fir = load_or_design_filter(freqs, magnitude_db)

    print("Exporting filter and generating CamillaDSP config...")
    filter_path, config_path = export(
        fir,
        SAMPLE_RATE,
        filters_dir=FILTERS_DIR,
        runtime_dir=RUNTIME_DIR,
        channels=CHANNELS,
        chunk_size=CHUNK_SIZE,
    )

    print(f"\nPhase 3 complete.")
    print(f"  FIR filter (WAV)     : {FILTERS_DIR / 'correction_filter.wav'}")
    print(f"  FIR filter (FLOAT32) : {filter_path}")
    print(f"  CamillaDSP config    : {config_path}")
    print()
    print("To start CamillaDSP with the generated config:")
    print(f"  camilladsp {config_path}")
    print()
    print("Edit runtime/camilladsp_config.yml to adjust capture/playback")
    print("device names (hw:0,0 / hw:0,1) to match your audio interface.")


if __name__ == "__main__":
    run()
