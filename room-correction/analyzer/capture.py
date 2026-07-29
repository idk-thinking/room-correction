import numpy as np
import sounddevice as sd
from pathlib import Path


def generate_log_sweep(
    duration: float = 5.0,
    f_start: float = 20.0,
    f_end: float = 20000.0,
    sample_rate: int = 48000,
    amplitude: float = 0.8,
) -> tuple[np.ndarray, np.ndarray]:
    t = np.linspace(0, duration, int(sample_rate * duration), endpoint=False)
    k = (f_end / f_start) ** (1.0 / duration)
    phase = 2 * np.pi * f_start * duration / np.log(k) * (k ** (t / duration) - 1)
    sweep = amplitude * np.sin(phase)
    fade_samples = int(0.01 * sample_rate)
    fade_in = np.linspace(0, 1, fade_samples)
    fade_out = np.linspace(1, 0, fade_samples)
    sweep[:fade_samples] *= fade_in
    sweep[-fade_samples:] *= fade_out
    return sweep, t


def play_and_record(
    sweep: np.ndarray,
    sample_rate: int = 48000,
    silence_padding: float = 0.5,
) -> np.ndarray:
    padding = np.zeros(int(sample_rate * silence_padding))
    playback_signal = np.concatenate([padding, sweep, padding])
    total_frames = len(playback_signal)
    recording = sd.playrec(
        playback_signal.astype(np.float32).reshape(-1, 1),
        samplerate=sample_rate,
        channels=1,
        dtype=np.float32,
    )
    sd.wait()
    recording_mono = recording.flatten()
    trim_samples = int(sample_rate * silence_padding)
    trimmed = recording_mono[trim_samples: trim_samples + len(sweep)]
    return trimmed


def save_measurement(signal: np.ndarray, sample_rate: int, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    np.savez(path, signal=signal, sample_rate=np.array(sample_rate))
