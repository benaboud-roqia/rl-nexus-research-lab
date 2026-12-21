<div align="center">

# RL Nexus Research Lab

**When does a learned policy beat a simple rule, and what does it cost?**

![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square&logo=python&logoColor=white)
![PyTorch CPU](https://img.shields.io/badge/PyTorch-CPU-EE4C2C?style=flat-square&logo=pytorch&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-172033?style=flat-square&logo=react)
![Docker Compose](https://img.shields.io/badge/Docker-Compose-2496ED?style=flat-square&logo=docker&logoColor=white)

[Results](#reference-results) · [Quick start](#quick-start) · [Reproduce the study](#reproduce-the-study) · [Research report in French](docs/reinforcement-learning-research-report.pdf)

**Roqia Benaboud**  
Master’s in Artificial Intelligence and Data Science  
Larbi Ben M’hidi University, Oum El Bouaghi, Algeria · December 2026

</div>

---

RL Nexus is an interactive lab for five reinforcement learning experiments you can run on a CPU. Step through a Python environment, train an agent, and compare its decisions with a baseline on the same scenarios. The interface shows saved measurements or live runs of the [original experiment code](experiments/).

**Start with NeuroGlove.** A fixed schedule takes 64 samples. A DQN agent takes about 54, but its reconstruction error rises by 7.5%. Would you accept that loss in accuracy to skip ten measurements? The lab lets you examine both sides of that decision.

## Five experiments

| Lab | Decision | Methods | What to watch |
|:---|:---|:---|:---|
| **01 · Verifiable rewards** | Compare two digits and produce one answer. | GRPO, PPO and supervised fine-tuning (SFT) | Does reward-based training improve test accuracy? |
| **02 · IoMT alerts** | Choose an alert threshold for simulated hospital devices. | DQN, PPO | How many false alarms occur per episode? |
| **03 · NeuroGlove** | Decide when to sample a synthetic signal. | DQN, Double DQN | How much error comes with fewer samples? |
| **04 · Cooperative dispatch** | Coordinate two agents serving two queues with a shared reward. | Independent Q-learning | How many tasks are lost? |
| **05 · Radio power** | Adjust continuous transmit power as the queue and channel change. | SAC, PPO | Can the agent reduce energy use while transmitting a similar load? |

## Reference results

The largest relative change was in dispatch. The agents lost **95.7% fewer tasks** than the baseline. The language experiment tells a different story. On the Tiny Transformer, continued SFT matched the mean accuracy of both RL methods.

### Control and coordination

| Metric ↓ | Baseline | Learned policy | Relative change |
|:---|---:|---:|---:|
| IoMT false alarms per episode | 5.750 | DQN · 0.938 ± 0.108 | **−83.7%** |
| NeuroGlove samples | 64 | DQN · 53.646 ± 10.424 | **−16.2%** |
| NeuroGlove error | 3.062 | DQN · 3.291 ± 0.283 | **+7.5%** |
| Dispatch tasks lost | 6.740 | Independent Q-learning · 0.290 ± 0.171 | **−95.7%** |
| Radio energy in abstract units | 16.000 | SAC · 13.403 ± 1.304 | **−16.2%** |

SAC transmitted a comparable load at lower energy cost. For IoMT, the false-alarm count alone cannot tell us how many genuine events the agent missed.

### Language and verifiable rewards

| Model | Protocol | Test accuracy ↑ |
|:---|:---|---:|
| Tiny Transformer | Continued SFT | 0.889 ± 0.000 |
| Tiny Transformer | GRPO | 0.889 ± 0.111 |
| Tiny Transformer | PPO | 0.889 ± 0.111 |
| DistilGPT-2 | Frozen backbone, before RL | 0.500 |
| DistilGPT-2 | Frozen backbone, after GRPO | 0.222 |
| DistilGPT-2 | Frozen backbone, after PPO | 0.222 |

With the DistilGPT-2 backbone frozen, both RL methods reduced accuracy by **27.8 percentage points**. This finding applies to the digit task and training protocol used here.

> **Reading the tables**  
> Values with ± show the mean and sample standard deviation across seeds **7, 42 and 91**. Relative changes use the displayed means and the baseline as the denominator. Higher return is better within each task. Reward scales differ across tasks.

[Full result tables](experiments/results/README.md) · [Versioned data](experiments/results/) · [Experiment notes](experiments/README.md)

## Quick start

Run commands from the repository root unless indicated otherwise.

### Docker Compose

With Docker Compose installed, build and start the application in one command.

```bash
docker compose up --build
```

Use the URLs printed by Compose. For a local development setup, follow the instructions below.

### Local development

You need **Python 3.12**, **Node.js 20+** and **npm**. The reference runs used CPU PyTorch, Gymnasium 1.4.0 and Stable-Baselines3 2.9.2. A GPU is optional.

<details open>
<summary><strong>Windows · PowerShell</strong></summary>

Install the dependencies once.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install torch --index-url https://download.pytorch.org/whl/cpu
.\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
.\.venv\Scripts\python.exe -m pip install -r experiments\requirements.txt
cd frontend
npm install
cd ..
```

Start both services with the [PowerShell launcher](scripts/start.ps1).

```powershell
.\scripts\start.ps1
```

To see separate logs, start the backend in one terminal and the frontend in a second terminal.

```powershell
# Terminal 1
.\.venv\Scripts\python.exe backend\run.py
```

```powershell
# Terminal 2
cd frontend
npm run dev
```

</details>

<details>
<summary><strong>Linux or macOS · Bash</strong></summary>

Install the dependencies once.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install torch
python -m pip install -r backend/requirements.txt
python -m pip install -r experiments/requirements.txt
(cd frontend && npm install)
```

Start each service in its own terminal.

```bash
# Terminal 1
source .venv/bin/activate
python backend/run.py
```

```bash
# Terminal 2
cd frontend
npm run dev
```

</details>

Open the [interactive lab](http://127.0.0.1:5173) in your browser. The local [API](http://127.0.0.1:8000) listens on port 8000.

**Optional NEXA assistant** — Copy [`.env.example`](.env.example) to `.env` to configure Ollama or a cloud API. Keep credentials on the backend and out of version control.

## How the lab works

```mermaid
flowchart TD
    UI["React laboratory"] -->|Training and evaluation requests| API["FastAPI backend"]
    API -->|Step or train| ENV["Original Python environments"]
    ENV -->|Observations and rewards| API
    API -->|Live metrics over WebSocket| UI
    API -->|Save checkpoints| RUN["Local runs"]
    EXP["Reproduction scripts"] -->|Run experiments| ENV
```

| Path | Purpose |
|:---|:---|
| [`experiments/`](experiments/) | Environments, trainers, tests and versioned reference results |
| [`backend/`](backend/) | FastAPI services for training, evaluation and live metrics |
| [`frontend/`](frontend/) | React interface for exploring the experiments |
| [`scripts/`](scripts/) | Launch and reproduction commands |
| [`docs/`](docs/) | Architecture, API documentation and research report |
| `runs/` | Local checkpoints excluded from version control |

[Architecture guide](docs/ARCHITECTURE.md) · [API guide](docs/API.md)

## Reproduce the study

Use the local environment created above. In a fresh terminal, activate it with `.\.venv\Scripts\Activate.ps1` on Windows or `source .venv/bin/activate` on Linux and macOS.

**Rebuild the reference tables** from the repository root.

```bash
python scripts/reproduce_reference.py
```

<details>
<summary><strong>Run the experiment pipeline step by step</strong></summary>

```bash
cd experiments
python -m unittest -v
python reproduce.py
python summarize.py
cd ..
```

</details>

<details>
<summary><strong>Run the DistilGPT-2 variant across all three seeds</strong></summary>

The first run needs internet access to download the model weights. This variant requires Transformers 4.57.3.

```bash
python -m pip install transformers==4.57.3
cd experiments
python reasoning/train.py --model distilgpt2 --seed 7
python reasoning/train.py --model distilgpt2 --seed 42
python reasoning/train.py --model distilgpt2 --seed 91
cd ..
```

</details>

Compare your results with the [reference tables](experiments/results/README.md). Match the model, training protocol, seeds and metric before interpreting a difference. For NeuroGlove, check both sample count and error.

### Tests and production build

With the virtual environment active, run the backend tests, experiment tests, frontend tests and frontend build.

```bash
python -m pytest backend/tests -q
cd experiments
python -m unittest -v
cd ../frontend
npm test
npm run build
cd ..
```

## Scope and limitations

These educational prototypes use generated examples and simulated environments. The study includes no patient records, captured network traffic or hardware measurements.

- **IoMT** — The simulator provides the correct label immediately for reward calculation. The reference tables do not use CICIoMT2024.
- **NeuroGlove** — The input is a synthetic scalar signal. The experiment does not measure electromyographic (EMG) activity.
- **Radio power** — Energy is the sum of squared power values, $\sum_t p_t^2$, in abstract units without physical calibration.
- **Evaluation** — Three seeds support exploratory comparisons. Clinical or operational use would require independent validation.

## Citation

The [full report](docs/reinforcement-learning-research-report.pdf) is written in French. To cite the accompanying study, use the following BibTeX entry.

```bibtex
@mastersthesis{benaboud2026rlnexus,
  author = {Benaboud, Roqia},
  title  = {Reinforcement Learning Across Five Environments},
  school = {Larbi Ben M'hidi University, Oum El Bouaghi},
  year   = {2026}
}
```
