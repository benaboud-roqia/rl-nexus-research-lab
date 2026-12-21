# Reinforcement learning experiments

[Windows start guide and GitHub publication](DEMARRAGE.md)

**Roqia Benaboud** · AI & Data Science · Five reproducible CPU experiments

When does a learned policy outperform a simple rule? Each project defines a decision, a reward and a comparison policy. The experiments use generated examples or simulations. All commands run from the repository root.

| Project | Comparison | Run |
|---|---|---|
| [01 · Verifiable rewards](reasoning/) | GRPO, PPO and supervised learning | `python reasoning/train.py` |
| [02 · IoMT alert thresholds](iomt/) | DQN and PPO | `python control.py iomt` |
| [03 · NeuroGlove sampling](glove/) | DQN and Double DQN | `python control.py glove` |
| [04 · Cooperative dispatch](agents/) | Independent Q-learning with shared rewards | `python agents/train.py` |
| [05 · Edge radio power](energy/) | SAC and PPO | `python control.py energy` |

## Quick start

Use Python 3.12 in a fresh virtual environment. The following example uses Windows PowerShell.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install torch --index-url https://download.pytorch.org/whl/cpu
python -m pip install -r requirements.txt
python -m unittest -v
python control.py iomt
```

On Linux or macOS activate with `source .venv/bin/activate`. On macOS install torch from the default package index. After setup the default experiments work offline. See [reasoning](reasoning/) for the optional pretrained model.

## Reproduce the tables

```bash
python reproduce.py
python summarize.py
```

The first command trains with seeds 7, 42 and 91. The second prints a Markdown table from local runs. The [reference tables and per-seed JSON](results/) are versioned separately. Models and metrics go to `runs/`. Reusing a seed overwrites the corresponding local run. Use `--seed 123` for another trial. For a smoke test use `--steps 256` in control.py, `--steps 5` in reasoning or `--episodes 10` in agents.

## Reading the results

- IoMT DQN averaged 0.94 false alarms per episode against 5.75 for the fixed threshold. The simulator deliberately makes normal traffic depend on device activity.
- NeuroGlove DQN took about 54 samples instead of 64. Its reconstruction error increased. Reporting both reveals the cost of sampling less.
- Cooperative agents reduced average lost jobs from 6.74 to 0.29 under asymmetric demand.
- SAC averaged 13.40 energy units against 16 for fixed power, with similar delivered workload. These units have no physical calibration.

The control tasks share [control.py](control.py), using Stable-Baselines3 for PPO, SAC and DQN with a custom one-step Double DQN update. Each trains for 8,192 environment steps and evaluates deterministic actions on 16 matched episodes of 64 ticks (seeds 100000–100015). Metrics are mean episode totals. Variability across seeds reflects training on a fixed evaluation set. Three trials are exploratory. Do not compare raw reward scales across tasks.

Tested on CPU with Python 3.12, PyTorch 2.16.0+cpu, NumPy 2.3.5, Gymnasium 1.4.0 and Stable-Baselines3 2.9.2. Hardware and library versions may change numerical results.

## Scope

Educational prototypes built with AI assistance. No patient data, hardware measurements, network captures or production integrations are included. No clinical or security deployment claims are made. Review reward assumptions before adapting a task.
