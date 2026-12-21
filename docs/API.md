# API

Base URL: `http://127.0.0.1:8000`

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/health` | Liveness |
| GET | `/api/hardware` | CPU, RAM, optional CUDA |
| GET | `/api/results` | Versioned benchmark catalog |
| GET | `/api/dashboard` | Command-center aggregates |
| POST | `/api/train/start` | Start a research training session |
| POST | `/api/train/{id}/pause` | Pause |
| POST | `/api/train/{id}/resume` | Resume |
| POST | `/api/train/{id}/stop` | Stop |
| WS | `/ws/training/{id}` | Stream measured metrics |
| POST | `/api/evaluate` | Evaluate a saved checkpoint |
| GET | `/api/replay/{project}` | Replay an episode on the original Python environment |
| POST | `/api/env/start` | Start a live environment session |
| POST | `/api/env/{id}/step` | Step the original environment |
| POST | `/api/reasoning/predict` | Query a trained digit model |
| POST | `/api/lab/prepare` | Train seed-7 reference policies if missing |
| POST | `/api/iomt/import` | Offline evaluation of a compatible CSV |
| POST | `/api/nexa/chat` | Assistant; keys remain on the server |
| GET | `/api/export/csv` | CSV of measured tables |
| GET | `/api/export/pdf` | PDF report |
| GET | `/api/export/latex?task=iomt` | LaTeX table |
| GET | `/api/export/notebook?task=iomt` | Jupyter notebook JSON |
