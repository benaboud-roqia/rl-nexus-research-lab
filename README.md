# RL Nexus Research Lab

Interactive reinforcement-learning laboratory.

**Roqia Benaboud**  
Master's in Artificial Intelligence and Data Science  
Larbi Ben M'hidi University, Oum El Bouaghi  
December 2026

RL Nexus Research Lab turns five reproducible CPU experiments into an interactive laboratory. The algorithms, evaluation protocols, and versioned results remain those of [`experiments/`](experiments/). The interface displays only recorded measurements or executions of the original Python code.

The accompanying report is available at [`docs/reinforcement-learning-research-report.pdf`](docs/reinforcement-learning-research-report.pdf). The report itself is written in French.

## Research question

When does a learned agent make better decisions than a simple rule? Each experiment compares several methods on the same scenarios and also reports what the agent gives up in order to improve reward.

## Experiments

| Code | Task | Methods | Environment |
|---|---|---|---|
| 01 | Verifiable rewards | GRPO, PPO, SFT, Tiny Transformer, DistilGPT-2 | Compare two digits, one output |
| 02 | IoMT alert thresholds | DQN, PPO | Synthetic hospital-device scores |
| 03 | NeuroGlove sampling | DQN, Double DQN | Synthetic scalar signal |
| 04 | Cooperative dispatch | Independent Q-learning | Two queues, two agents, shared reward |
| 05 | Radio power | SAC, PPO | Queue, channel quality, continuous power |

## Reference results

Mean ± sample standard deviation over seeds 7, 42, and 91. A higher return is better within a task. Scales are not comparable across tasks.

| Experiment | Observation |
|---|---|
| Language, Tiny Transformer | GRPO, PPO, and continued SFT reach 0.889 ± 0.111, 0.889 ± 0.111, and 0.889 ± 0.000 test accuracy. |
| Language, DistilGPT-2 | GRPO and PPO move from 0.500 to 0.222 test accuracy under the frozen-backbone protocol. |
| IoMT | DQN reduces false alarms from 5.750 to 0.938 ± 0.108 per episode. |
| NeuroGlove | DQN takes 53.646 ± 10.424 samples instead of 64. Error moves from 3.062 to 3.291 ± 0.283. |
| Dispatch | Independent Q-learning reduces lost tasks from 6.740 to 0.290 ± 0.171. |
| Energy | SAC uses 13.403 ± 1.304 abstract units, against 16.000 for fixed power, with comparable transmitted load. |

Full tables are in [`experiments/results/`](experiments/results/).

## Repository layout

```text
experiments/     tasks, trainers, tests, and versioned results
backend/         FastAPI, training, evaluation, WebSocket
frontend/        React laboratory interface
docs/            architecture, API, and report
scripts/         reproduction of the reference tables
runs/            local checkpoints, not versioned
```

The laboratories step the original Python environments. Training, checkpoints, and live metrics go through the backend.

## Requirements

- Python 3.12
- Node.js 20 or newer
- npm
- A CPU sufficient for the reference experiments

The initial runs used CPU PyTorch, Gymnasium 1.4.0, and Stable-Baselines3 2.9.2.

## Installation

Windows, from the repository root:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install torch --index-url https://download.pytorch.org/whl/cpu
.\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
.\.venv\Scripts\python.exe -m pip install -r experiments\requirements.txt
cd frontend
npm install
cd ..
```

Linux or macOS:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install torch
pip install -r backend/requirements.txt
pip install -r experiments/requirements.txt
cd frontend && npm install && cd ..
```

Copy [`.env.example`](.env.example) to `.env` only if the NEXA assistant should use Ollama or a cloud API. Keys stay on the backend.

## Run

Terminal 1, backend:

```powershell
.\.venv\Scripts\python.exe backend\run.py
```

Terminal 2, interface:

```powershell
cd frontend
npm run dev
```

Open [http://127.0.0.1:5173](http://127.0.0.1:5173). The API listens on [http://127.0.0.1:8000](http://127.0.0.1:8000).

On Windows, [`scripts/start.ps1`](scripts/start.ps1) starts both processes.

## Docker

```bash
docker compose up --build
```

## Tests

```powershell
.\.venv\Scripts\python.exe -m pytest backend\tests -q
cd experiments
..\.venv\Scripts\python.exe -m unittest -v
cd ..\frontend
npm test
npm run build
```

## Reproduce the tables

From the repository root:

```bash
python scripts/reproduce_reference.py
```

From `experiments/`:

```bash
python -m unittest -v
python reproduce.py
python summarize.py
```

The DistilGPT-2 variant downloads weights on the first run:

```bash
cd experiments
python reasoning/train.py --model distilgpt2 --seed 7
```

Repeat with seeds 42 and 91. This variant requires `transformers==4.57.3`.

## Documentation

- [Architecture](docs/ARCHITECTURE.md)
- [API](docs/API.md)
- [Original experiment notes](experiments/README.md)
- [Reference tables](experiments/results/README.md)
- [Report](docs/reinforcement-learning-research-report.pdf)

## Scientific scope

These experiments are educational prototypes on generated examples and simulated environments.

- No patient data, network capture, or hardware measurement enters the results.
- NeuroGlove signals are synthetic and are not EMG.
- Energy units are abstract totals in \(p^2\), with no physical calibration.
- The IoMT simulator immediately provides the label used by the reward. CICIoMT2024 was not used for the versioned tables.
- Three seeds remain exploratory. A return gain is not evidence of clinical or operational deployment.
- The DistilGPT-2 accuracy drop after GRPO and PPO is a measured result of this protocol. It is kept as recorded.

## Citation

```bibtex
@mastersthesis{benaboud2026rlnexus,
  author = {Benaboud, Roqia},
  title  = {Reinforcement Learning Across Five Environments},
  school = {Larbi Ben M'hidi University, Oum El Bouaghi},
  year   = {2026}
}
```
