import numpy as np
import matplotlib.pyplot as plt
from matplotlib.ticker import LogFormatter

from analyzer.filter_design import smooth_octave_bands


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
        m = smooth_octave_bands(f, m, smoothing_octaves)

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
    before = smooth_octave_bands(f, magnitude_before_db[mask], smoothing_octaves)
    after = smooth_octave_bands(f, magnitude_after_db[mask], smoothing_octaves)

    fig, ax = plt.subplots(figsize=(12, 5))
    ax.semilogx(f, before, linewidth=1.2, color="#F44336", label="Before correction")
    ax.semilogx(f, after, linewidth=1.2, color="#4CAF50", label="After correction")
    ax.set_xlim(f_min, f_max)
    ax.set_xlabel("Frequency (Hz)")
    ax.set_ylabel("Magnitude (dBFS)")
    ax.set_title("Frequency Response — Before / After Correction")
    ax.legend()
    ax.grid(True, which="both", alpha=0.3)
    ax.xaxis.set_major_formatter(LogFormatter(base=10, labelOnlyBase=False))
    plt.tight_layout()
    return fig


def plot_impulse_response(
    impulse_response: np.ndarray,
    sample_rate: int = 48000,
    title: str = "Impulse Response",
    window_ms: float = 50.0,
) -> plt.Figure:
    n = min(len(impulse_response), int(sample_rate * window_ms / 1000))
    t_ms = np.arange(n) / sample_rate * 1000

    fig, ax = plt.subplots(figsize=(12, 4))
    ax.plot(t_ms, impulse_response[:n], linewidth=0.8, color="#9C27B0")
    ax.set_xlabel("Time (ms)")
    ax.set_ylabel("Amplitude")
    ax.set_title(title)
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    return fig
