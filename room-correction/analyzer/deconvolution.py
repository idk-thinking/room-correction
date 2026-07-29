import numpy as np
from scipy.fft import rfft, irfft, rfftfreq


def deconvolve_sweep(
    recorded: np.ndarray,
    sweep: np.ndarray,
    sample_rate: int = 48000,
    regularization: float = 1e-6,
) -> np.ndarray:
    n = max(len(recorded), len(sweep))
    fft_size = 2 ** int(np.ceil(np.log2(2 * n)))
    recorded_spectrum = rfft(recorded, n=fft_size)
    sweep_spectrum = rfft(sweep, n=fft_size)
    sweep_power = np.abs(sweep_spectrum) ** 2
    threshold = regularization * np.max(sweep_power)
    inverse_filter = np.conj(sweep_spectrum) / (sweep_power + threshold)
    ir_spectrum = recorded_spectrum * inverse_filter
    impulse_response = irfft(ir_spectrum, n=fft_size)
    peak_index = np.argmax(np.abs(impulse_response))
    start = max(0, peak_index - int(0.005 * sample_rate))
    end = min(len(impulse_response), peak_index + int(0.1 * sample_rate))
    return impulse_response[start:end]


def compute_frequency_response(
    impulse_response: np.ndarray,
    sample_rate: int = 48000,
    fft_size: int = 65536,
) -> tuple[np.ndarray, np.ndarray]:
    window = np.hanning(len(impulse_response))
    spectrum = rfft(impulse_response * window, n=fft_size)
    freqs = rfftfreq(fft_size, d=1.0 / sample_rate)
    magnitude_db = 20 * np.log10(np.abs(spectrum) + 1e-12)
    return freqs, magnitude_db
