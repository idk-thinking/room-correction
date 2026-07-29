# Room Acoustic Correction

A Python tool for measuring and correcting the acoustic response of a room and speaker system, inspired by Dirac Live.

## Project structure

```
room-correction/
├── analyzer/
│   ├── capture.py            # sweep generation and simultaneous play/record
│   ├── deconvolution.py      # impulse response extraction via spectral division
│   ├── ir_analysis.py        # minimum-phase / excess-phase split, time windowing
│   ├── filter_design.py      # psychoacoustic smoothing and FIR filter design
│   ├── export_camilladsp.py  # FIR export and CamillaDSP YAML config generation
│   └── plots.py              # frequency response plots (before/after)
├── runtime/
│   └── camilladsp_config.yml
├── ui/                       # FastAPI backend + simple frontend (Phase 3+)
├── filters/                  # exported FIR filter files
├── measurements/             # saved sweep recordings and impulse responses
└── requirements.txt
```

## Setup

```bash
cd room-correction
pip install -r requirements.txt
```

> `sounddevice` requires PortAudio. On Linux: `sudo apt install libportaudio2`.  
> On macOS it ships with the wheel. On Windows install the official PortAudio DLL.

## Phase 1 — Measurement and impulse response

Run a full measurement cycle (sweep playback + recording + deconvolution + plot):

```bash
python run_phase1.py
```

The script will:
1. Generate a 20 Hz – 20 kHz logarithmic sine sweep (5 s).
2. Play it through your default output device while recording from the default input device simultaneously.
3. Deconvolve the recording to extract the room impulse response.
4. Plot and save the resulting frequency response to `measurements/frequency_response.png`.

### Public API (Phase 1)

#### `analyzer/capture.py`

| Function | Purpose |
|---|---|
| `generate_log_sweep(duration, f_start, f_end, sample_rate, amplitude)` | Returns `(sweep, time)` arrays for a logarithmic sine sweep |
| `play_and_record(sweep, sample_rate, silence_padding)` | Plays the sweep and returns the trimmed mono recording |
| `save_measurement(signal, sample_rate, path)` | Saves a signal to a `.npz` file |

#### `analyzer/deconvolution.py`

| Function | Purpose |
|---|---|
| `deconvolve_sweep(recorded, sweep, sample_rate, regularization)` | Extracts the impulse response via Wiener-regularised spectral division |
| `compute_frequency_response(impulse_response, sample_rate, fft_size)` | Returns `(freqs, magnitude_db)` arrays |

#### `analyzer/plots.py`

| Function | Purpose |
|---|---|
| `plot_frequency_response(freqs, magnitude_db, ...)` | Single-curve frequency response plot |
| `plot_before_after(freqs, before_db, after_db, ...)` | Overlaid before/after comparison plot |

## Roadmap

| Phase | Description |
|---|---|
| **1** ✅ | Sweep capture + deconvolution + frequency response plot |
| **2** | IR analysis (min-phase split, time windowing) + FIR filter design |
| **3** | CamillaDSP filter export + YAML config generation |
| **4** | FastAPI web UI (trigger measurement, view plots, load filter) |
