import sys
import json
import os
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))

import numpy as np

MEASUREMENTS_DIR = ROOT / "measurements"
FILTERS_DIR = ROOT / "filters"
RUNTIME_DIR = ROOT / "runtime"
SAMPLE_RATE = 48000
F_START = 20.0
F_END = 20000.0


def cmd_status():
    ir_path = MEASUREMENTS_DIR / "impulse_response.npz"
    filter_path = FILTERS_DIR / "correction_filter.npz"
    last_measured_at = None
    if ir_path.exists():
        last_measured_at = ir_path.stat().st_mtime
        import datetime
        last_measured_at = datetime.datetime.fromtimestamp(last_measured_at).isoformat()
    print(json.dumps({
        "hasMeasurement": ir_path.exists(),
        "hasFilter": filter_path.exists(),
        "isMeasuring": False,
        "lastMeasuredAt": last_measured_at,
    }))


def _load_ir():
    ir_path = MEASUREMENTS_DIR / "impulse_response.npz"
    if not ir_path.exists():
        return None
    return np.load(ir_path)["signal"]


def _compute_freq_response(ir):
    from analyzer.deconvolution import compute_frequency_response
    from analyzer.filter_design import smooth_octave_bands
    freqs, mag_db = compute_frequency_response(ir, SAMPLE_RATE)
    smoothed = smooth_octave_bands(freqs, mag_db, octaves=1 / 6)
    mask = (freqs >= F_START) & (freqs <= F_END)
    return freqs[mask].tolist(), mag_db[mask].tolist(), smoothed[mask].tolist()


def cmd_frequency_response():
    from analyzer.ir_analysis import apply_time_window, split_minimum_excess_phase
    ir_raw = _load_ir()
    if ir_raw is None:
        print(json.dumps({"error": "No measurement available"}), file=sys.stderr)
        sys.exit(1)
    ir_w = apply_time_window(ir_raw, SAMPLE_RATE)
    ir_min, _ = split_minimum_excess_phase(ir_w)
    freqs, mag_db, smoothed = _compute_freq_response(ir_min)
    print(json.dumps({"freqs": freqs, "magnitudeDb": mag_db, "smoothedDb": smoothed}))


def cmd_design_filter(num_taps=4095, target_style="flat", max_boost_db=12.0):
    from analyzer.ir_analysis import apply_time_window, split_minimum_excess_phase
    from analyzer.deconvolution import compute_frequency_response
    from analyzer.filter_design import (
        smooth_octave_bands, build_target_curve,
        design_fir_correction_filter, save_fir_filter,
    )
    ir_raw = _load_ir()
    if ir_raw is None:
        print(json.dumps({"error": "No measurement available"}), file=sys.stderr)
        sys.exit(1)
    ir_w = apply_time_window(ir_raw, SAMPLE_RATE)
    ir_min, _ = split_minimum_excess_phase(ir_w)
    freqs, mag_db = compute_frequency_response(ir_min, SAMPLE_RATE)
    mag_smooth = smooth_octave_bands(freqs, mag_db, octaves=1 / 6)
    target = build_target_curve(freqs, style=target_style)
    fir = design_fir_correction_filter(
        freqs, mag_smooth, SAMPLE_RATE,
        num_taps=int(num_taps), target_db=target,
        f_min=F_START, f_max=F_END, max_boost_db=float(max_boost_db),
    )
    save_fir_filter(fir, SAMPLE_RATE, FILTERS_DIR / "correction_filter.npz")
    print(json.dumps({"success": True, "numTaps": len(fir)}))


def cmd_corrected_response():
    from analyzer.ir_analysis import apply_time_window, split_minimum_excess_phase
    from analyzer.deconvolution import compute_frequency_response
    from analyzer.filter_design import (
        smooth_octave_bands, apply_fir_filter,
    )
    ir_raw = _load_ir()
    filter_path = FILTERS_DIR / "correction_filter.npz"
    if ir_raw is None or not filter_path.exists():
        print(json.dumps({"error": "No measurement or filter available"}), file=sys.stderr)
        sys.exit(1)
    ir_w = apply_time_window(ir_raw, SAMPLE_RATE)
    ir_min, _ = split_minimum_excess_phase(ir_w)
    freqs, mag_db = compute_frequency_response(ir_min, SAMPLE_RATE)
    smoothed = smooth_octave_bands(freqs, mag_db, octaves=1 / 6)
    fir = np.load(filter_path)["coefficients"]
    ir_corr = apply_fir_filter(ir_min, fir)
    freqs_c, mag_c = compute_frequency_response(ir_corr, SAMPLE_RATE)
    mask = (freqs >= F_START) & (freqs <= F_END)
    mask_c = (freqs_c >= F_START) & (freqs_c <= F_END)
    print(json.dumps({
        "freqs": freqs[mask].tolist(),
        "beforeDb": smoothed[mask].tolist(),
        "afterDb": mag_c[mask_c].tolist(),
    }))


def cmd_export():
    from analyzer.export_camilladsp import export as do_export
    filter_path = FILTERS_DIR / "correction_filter.npz"
    if not filter_path.exists():
        print(json.dumps({"error": "No filter available"}), file=sys.stderr)
        sys.exit(1)
    fir = np.load(filter_path)["coefficients"]
    fir_path, config_path = do_export(
        fir, SAMPLE_RATE,
        filters_dir=FILTERS_DIR,
        runtime_dir=RUNTIME_DIR,
        channels=2,
    )
    print(json.dumps({
        "success": True,
        "filterWavPath": str(FILTERS_DIR / "correction_filter.wav"),
        "filterRawPath": str(fir_path),
        "configPath": str(config_path),
        "camillaDspCommand": f"camilladsp {config_path}",
    }))


def cmd_measure():
    from analyzer.capture import generate_log_sweep, play_and_record, save_measurement
    from analyzer.deconvolution import deconvolve_sweep
    MEASUREMENTS_DIR.mkdir(parents=True, exist_ok=True)
    sweep, _ = generate_log_sweep(
        duration=5.0, f_start=F_START, f_end=F_END, sample_rate=SAMPLE_RATE
    )
    recording = play_and_record(sweep, sample_rate=SAMPLE_RATE)
    save_measurement(recording, SAMPLE_RATE, MEASUREMENTS_DIR / "recording_raw.npz")
    ir = deconvolve_sweep(recording, sweep, sample_rate=SAMPLE_RATE)
    save_measurement(ir, SAMPLE_RATE, MEASUREMENTS_DIR / "impulse_response.npz")
    print(json.dumps({"success": True}))


if __name__ == "__main__":
    command = sys.argv[1] if len(sys.argv) > 1 else ""
    if command == "status":
        cmd_status()
    elif command == "frequency-response":
        cmd_frequency_response()
    elif command == "design-filter":
        num_taps = int(sys.argv[2]) if len(sys.argv) > 2 else 4095
        target_style = sys.argv[3] if len(sys.argv) > 3 else "flat"
        max_boost_db = float(sys.argv[4]) if len(sys.argv) > 4 else 12.0
        cmd_design_filter(num_taps, target_style, max_boost_db)
    elif command == "corrected-response":
        cmd_corrected_response()
    elif command == "export":
        cmd_export()
    elif command == "measure":
        cmd_measure()
    else:
        print(json.dumps({"error": f"Unknown command: {command}"}), file=sys.stderr)
        sys.exit(1)
