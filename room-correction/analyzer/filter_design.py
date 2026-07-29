import numpy as np
from scipy.signal import firwin2


def smooth_octave_bands(
    freqs: np.ndarray,
    magnitude_db: np.ndarray,
    octaves: float = 1 / 6,
) -> np.ndarray:
    smoothed = np.copy(magnitude_db)
    for i, fc in enumerate(freqs):
        if fc <= 0:
            continue
        f_low = fc * 2 ** (-octaves / 2)
        f_high = fc * 2 ** (octaves / 2)
        band = (freqs >= f_low) & (freqs <= f_high)
        if band.sum() > 0:
            smoothed[i] = magnitude_db[band].mean()
    return smoothed


def build_target_curve(
    freqs: np.ndarray,
    style: str = "flat",
) -> np.ndarray:
    target = np.zeros(len(freqs))
    if style == "house":
        for i, f in enumerate(freqs):
            if f <= 0:
                continue
            bass = 3.0 * np.exp(-((np.log2(max(f, 1)) - np.log2(50)) ** 2) / 2)
            hf_roll = -3.0 * max(
                0,
                (np.log10(f) - np.log10(3000))
                / (np.log10(20000) - np.log10(3000)),
            )
            target[i] = bass + hf_roll
    return target


def design_fir_correction_filter(
    freqs: np.ndarray,
    magnitude_db: np.ndarray,
    sample_rate: int = 48000,
    num_taps: int = 4095,
    target_db: np.ndarray | None = None,
    f_min: float = 20.0,
    f_max: float = 20000.0,
    max_boost_db: float = 12.0,
) -> np.ndarray:
    if num_taps % 2 == 0:
        num_taps += 1

    if target_db is None:
        target_db = np.zeros(len(freqs))

    mask = (freqs >= f_min) & (freqs <= f_max)

    # Work in relative dB: normalise to the passband median so the correction
    # flattens deviations from the average level rather than from 0 dBFS.
    passband_median = np.median(magnitude_db[mask])
    relative_db = magnitude_db - passband_median

    correction_db = np.clip(target_db[mask] - relative_db[mask], -max_boost_db, max_boost_db)
    correction_linear = 10 ** (correction_db / 20)

    nyquist = sample_rate / 2
    dense_freqs = np.linspace(f_min, f_max, 512)
    dense_gains = np.interp(dense_freqs, freqs[mask], correction_linear)

    freqs_norm = np.concatenate([[0.0], dense_freqs / nyquist, [1.0]])
    gains_full = np.concatenate([[dense_gains[0]], dense_gains, [dense_gains[-1]]])

    return firwin2(num_taps, freqs_norm, gains_full, window="hann")


def apply_fir_filter(
    signal: np.ndarray,
    fir_coefficients: np.ndarray,
) -> np.ndarray:
    from scipy.signal import fftconvolve

    filtered = fftconvolve(signal, fir_coefficients, mode="full")
    delay = len(fir_coefficients) // 2
    return filtered[delay : delay + len(signal)]


def save_fir_filter(
    coefficients: np.ndarray,
    sample_rate: int,
    path,
) -> None:
    from pathlib import Path

    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    np.savez(path, coefficients=coefficients, sample_rate=np.array(sample_rate))
