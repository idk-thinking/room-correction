# Room Correction — Acoustic DSP Workbench

A room acoustic correction app inspired by Dirac Live. Measures the frequency response of a room and speaker system via a sine sweep, designs a FIR correction filter, and exports it for real-time playback via CamillaDSP.

## Run & Operate

- **UI** — `pnpm --filter @workspace/room-correction-ui run dev` (Vite, reads `PORT`)
- **API** — `pnpm --filter @workspace/api-server run dev` (Express 5, reads `PORT`)
- Typecheck all packages: `pnpm run typecheck`
- Build all packages: `pnpm run build`
- Regenerate API hooks and Zod schemas: `pnpm --filter @workspace/api-spec run codegen`
- Python deps: managed by `uv` — run `uv sync` to install; deps declared in `pyproject.toml`

No database is required — the project stores measurements and filters as `.npz`/`.wav` files under `room-correction/measurements/` and `room-correction/filters/`.

## Stack

- **Monorepo**: pnpm workspaces, Node.js 24, TypeScript 5.9
- **API**: Express 5 (`artifacts/api-server`) — bridges HTTP to Python via child_process
- **UI**: React + Vite + Tailwind + shadcn/ui (`artifacts/room-correction-ui`)
- **DSP engine**: Python 3.11 with numpy, scipy, sounddevice, matplotlib (`room-correction/`)
- **Validation**: Zod v4 + Orval-generated types from OpenAPI spec (`lib/api-spec/openapi.yaml`)
- **Runtime playback**: CamillaDSP (external, installed separately on host)

## Where things live

- `room-correction/analyzer/` — Python DSP modules (capture, deconvolution, IR analysis, filter design, CamillaDSP export, plots)
- `room-correction/ui/api_helper.py` — CLI bridge; Express routes call this via `spawn("python3", [...])`
- `artifacts/api-server/src/routes/measurement.ts` — all `/api/measurement/*` routes
- `lib/api-spec/openapi.yaml` — source of truth for the API contract
- `lib/api-zod/` and `lib/api-client-react/` — generated Zod schemas and React Query hooks
- `room-correction/measurements/` — saved sweep recordings and impulse responses (`.npz`)
- `room-correction/filters/` — exported FIR filter files (`.npz`, `.wav`, `.raw`)
- `room-correction/runtime/` — generated CamillaDSP YAML config

## Architecture decisions

- The Express API server does not call Python directly; it shells out to `room-correction/ui/api_helper.py` with a subcommand string, keeping Python and Node decoupled.
- Audio I/O via `sounddevice` requires PortAudio — provided by `replit.nix` (`portaudio` package). Replit's sandbox has no real audio hardware, so actual sweep capture must run on a local machine.
- No database; persistence is file-based (`.npz` for arrays, `.wav` for filter audio, YAML for CamillaDSP config).
- API types are code-generated from the OpenAPI spec — never hand-edit `lib/api-zod/` or `lib/api-client-react/src/generated/`; run codegen instead.
- CamillaDSP is out-of-process and installed separately; this app only generates its config and filter files.

## Product

Three-phase workflow exposed via a web UI:
1. **Measurement** — trigger a sine sweep, capture the room response, compute the impulse response and frequency response chart.
2. **Filter Design** — load the impulse response, apply windowing and minimum-phase extraction, design a FIR correction filter, show before/after frequency response.
3. **Export** — write the FIR filter as `.wav`/`.raw` and generate a CamillaDSP YAML config for real-time playback.

## Gotchas

- `sounddevice` requires real audio hardware; the sweep capture will fail inside Replit's cloud sandbox. Use the Python CLI runners (`run_phase1.py`, `run_phase2.py`, `run_phase3.py`) on a local machine to generate measurements, then upload the `.npz` files to `room-correction/measurements/` and continue with filter design + export via the web UI.
- Python packages are managed by `uv`. If `python3` can't find `numpy`/`scipy`, run `uv sync` from the workspace root first.
- After editing the OpenAPI spec, always run codegen before running the API server or the TypeScript build will fail.

## User preferences

- No comments in code — prefer clear naming over inline comments.
- Modular: each file has one clear responsibility.
