import numpy as np
import matplotlib.pyplot as plt
from matplotlib.ticker import LogFormatter


def plot_frequency_response(
    freqs: np.ndarray,
    magnitude_db: np.ndarray,
    title: str = "Frequency Response",
    f_min: float = 20.0,
    f_max: float = 20000.0,
    smoothing_octaves: float = 1 / 12,
) -> plt.Figure:
    mask = (freqs >= f_min) & (freqs <= f_max)
    f = freqs[mask]
    m = magnitude_db[mask]

    if smoothing_octaves > 0:
        m = _smooth_in_octaves(f, m, smoothing_octaves)

    fig, ax = plt.subplots(figsize=(12, 5))
    ax.semilogx(f, m, linewidth=1.2, color="#2196F3")
    ax.set_xlim(f_min, f_max)
    ax.set_xlabel("Frequency (Hz)")
    ax.set_ylabel("Magnitude (dBFS)")
    ax.set_title(title)
    ax.grid(True, which="both", alpha=0.3)
    ax.xaxis.set_major_formatter(LogFormatter(base=10, labelOnlyBase=False))
    plt.tight_layout()
    return fig


def plot_before_after(
    freqs: np.ndarray,
    magnitude_before_db: np.ndarray,
    magnitude_after_db: np.ndarray,
    f_min: float = 20.0,
    f_max: float = 20000.0,
    smoothing_octaves: float = 1 / 6,
) -> plt.Figure:
    mask = (freqs >= f_min) & (freqs <= f_max)
    f = freqs[mask]
    before = _smooth_in_octaves(f, magnitude_before_db[mask], smoothing_octaves)
    after = _smooth_in_octaves(f, magnitude_after_db[mask], smoothing_octaves)

    fig, ax = plt.subplots(figsize=(12, 5))
    ax.semilogx(f, before, linewidth=1.2, color="#F44336", label="Before correction")
    ax.semilogx(f, after, linewidth=1.2, color="#4CAF50", label="After correction")
    ax.set_xlim(f_min, f_max)
    ax.set_xlabel("Frequency (Hz)")
    ax.set_ylabel("Magnitude (dBFS)")
    ax.set_title("Frequency Response — Before / After")
    ax.legend()
    ax.grid(True, which="both", alpha=0.3)
    ax.xaxis.set_major_formatter(LogFormatter(base=10, labelOnlyBase=False))
    plt.tight_layout()
    return fig


def _smooth_in_octaves(
    freqs: np.ndarray,
    magnitude_db: np.ndarray,
    octaves: float,
) -> np.ndarray:
    smoothed = np.copy(magnitude_db)
    for i, fc in enumerate(freqs):
        f_low = fc * 2 ** (-octaves / 2)
        f_high = fc * 2 ** (octaves / 2)
        band_mask = (freqs >= f_low) & (freqs <= f_high)
        if band_mask.sum() > 0:
            smoothed[i] = magnitude_db[band_mask].mean()
    return smoothed
