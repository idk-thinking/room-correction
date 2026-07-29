import numpy as np
from scipy.fft import rfft, irfft


def apply_time_window(
    impulse_response: np.ndarray,
    sample_rate: int = 48000,
    window_ms: float = 80.0,
    fade_out_ms: float = 10.0,
) -> np.ndarray:
    window_samples = min(int(sample_rate * window_ms / 1000), len(impulse_response))
    fade_samples = min(int(sample_rate * fade_out_ms / 1000), window_samples)
    windowed = np.zeros(len(impulse_response))
    windowed[:window_samples] = impulse_response[:window_samples]
    fade = np.linspace(1.0, 0.0, fade_samples)
    windowed[window_samples - fade_samples : window_samples] *= fade
    return windowed


def split_minimum_excess_phase(
    impulse_response: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    n = len(impulse_response)
    fft_size = 2 ** int(np.ceil(np.log2(n)))

    spectrum = np.fft.fft(impulse_response, n=fft_size)
    log_magnitude = np.log(np.abs(spectrum) + 1e-10)

    cepstrum = np.real(np.fft.ifft(log_magnitude))

    cepstral_window = np.zeros(fft_size)
    cepstral_window[0] = 1.0
    cepstral_window[1 : fft_size // 2] = 2.0
    cepstral_window[fft_size // 2] = 1.0

    min_phase_log_spectrum = np.fft.fft(cepstrum * cepstral_window)
    min_phase_spectrum = np.exp(min_phase_log_spectrum)
    min_phase_ir = np.real(np.fft.ifft(min_phase_spectrum))[:n]

    spectrum_original = np.fft.fft(impulse_response, n=fft_size)
    excess_phase_spectrum = spectrum_original / (min_phase_spectrum + 1e-10)
    excess_phase_ir = np.real(np.fft.ifft(excess_phase_spectrum))[:n]

    return min_phase_ir, excess_phase_ir


def peak_to_onset(impulse_response: np.ndarray) -> int:
    return int(np.argmax(np.abs(impulse_response)))
