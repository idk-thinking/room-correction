import struct
import wave
from pathlib import Path

import numpy as np
import yaml


def save_fir_as_wav(
    coefficients: np.ndarray,
    sample_rate: int,
    path: Path,
) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    peak = np.max(np.abs(coefficients))
    if peak > 0:
        normalized = coefficients / peak
    else:
        normalized = coefficients
    samples_int16 = np.clip(normalized * 32767, -32768, 32767).astype(np.int16)
    with wave.open(str(path), "w") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(samples_int16.tobytes())


def save_fir_as_raw_f32(
    coefficients: np.ndarray,
    path: Path,
) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    coefficients.astype(np.float32).tofile(path)


def build_camilladsp_config(
    filter_path: Path,
    sample_rate: int = 48000,
    channels: int = 2,
    chunk_size: int = 1024,
    filter_format: str = "FLOAT32LE",
) -> dict:
    filter_path = Path(filter_path)
    return {
        "devices": {
            "samplerate": sample_rate,
            "chunksize": chunk_size,
            "capture": {
                "type": "Alsa",
                "channels": channels,
                "device": "hw:0,0",
                "format": "S32LE",
            },
            "playback": {
                "type": "Alsa",
                "channels": channels,
                "device": "hw:0,1",
                "format": "S32LE",
            },
        },
        "filters": {
            "room_correction": {
                "type": "Conv",
                "parameters": {
                    "type": filter_format,
                    "filename": str(filter_path.resolve()),
                    "channel": 0,
                },
            }
        },
        "pipeline": [
            {
                "type": "Filter",
                "channel": ch,
                "names": ["room_correction"],
            }
            for ch in range(channels)
        ],
    }


def export(
    coefficients: np.ndarray,
    sample_rate: int,
    filters_dir: Path,
    runtime_dir: Path,
    channels: int = 2,
    chunk_size: int = 1024,
) -> tuple[Path, Path]:
    filters_dir = Path(filters_dir)
    runtime_dir = Path(runtime_dir)
    runtime_dir.mkdir(parents=True, exist_ok=True)

    filter_wav_path = filters_dir / "correction_filter.wav"
    save_fir_as_wav(coefficients, sample_rate, filter_wav_path)

    filter_f32_path = filters_dir / "correction_filter.raw"
    save_fir_as_raw_f32(coefficients, filter_f32_path)

    config = build_camilladsp_config(
        filter_path=filter_f32_path,
        sample_rate=sample_rate,
        channels=channels,
        chunk_size=chunk_size,
        filter_format="FLOAT32LE",
    )

    config_path = runtime_dir / "camilladsp_config.yml"
    with open(config_path, "w") as f:
        yaml.dump(config, f, default_flow_style=False, sort_keys=False)

    return filter_f32_path, config_path
