"""Load versioned benchmark JSON. Never invent scores."""

from __future__ import annotations

import json
import statistics
from pathlib import Path

from .config import settings

SEEDS = (7, 42, 91)
TASKS = [
    "reasoning-tiny",
    "reasoning-distilgpt2",
    "iomt",
    "glove",
    "agents",
    "energy",
]


def results_dir() -> Path:
    return Path(settings.nexus_experiments_dir) / "results"


def load_run(task: str, seed: int) -> dict | None:
    path = results_dir() / f"{task}-{seed}" / "metrics.json"
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def all_runs() -> list[dict]:
    rows = []
    for task in TASKS:
        for seed in SEEDS:
            payload = load_run(task, seed)
            if payload:
                rows.append({"task": task, "seed": seed, **payload})
    return rows


def summarize_task(task: str) -> dict:
    runs = [load_run(task, s) for s in SEEDS]
    if any(r is None for r in runs):
        return {"task": task, "available": False, "methods": {}}
    scores = [r["scores"] for r in runs]  # type: ignore[index]
    methods = {}
    for method in scores[0]:
        methods[method] = {}
        for metric in scores[0][method]:
            values = [row[method][metric] for row in scores]
            methods[method][metric] = {
                "mean": round(statistics.mean(values), 5),
                "std": round(statistics.stdev(values), 5) if len(values) > 1 else 0.0,
                "values": values,
                "seeds": list(SEEDS),
            }
    return {
        "task": task,
        "available": True,
        "n_seeds": 3,
        "note": "Mean ± sample standard deviation over training seeds 7, 42 and 91.",
        "methods": methods,
        "per_seed": {str(s): load_run(task, s) for s in SEEDS},
    }


def catalog() -> dict:
    return {task: summarize_task(task) for task in TASKS}


def dashboard_stats() -> dict:
    runs = all_runs()
    trained = 0
    returns = []
    for run in runs:
        scores = run.get("scores", {})
        trained += max(0, len(scores) - (1 if "fixed" in scores or "warmup" in scores else 0))
        for method, metrics in scores.items():
            if "return" in metrics:
                returns.append(metrics["return"])
            if "test_accuracy" in metrics:
                returns.append(metrics["test_accuracy"])
    return {
        "total_experiments": len(runs),
        "trained_models": trained,
        "reference_seeds": list(SEEDS),
        "projects": 5,
        "mean_reported_score": round(statistics.mean(returns), 5) if returns else None,
        "source": "experiments/results — versioned measured runs",
        "fabricated": False,
    }
