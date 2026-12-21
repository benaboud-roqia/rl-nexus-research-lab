# Architecture

RL Nexus separates a browser laboratory from the original Python experiments.

```
Browser (React + Three.js + Plotly)
        |  REST / WebSocket
FastAPI research backend
        |  imports
experiments/   original tasks, trainers, versioned results
        |
SQLite experiment log + runs/ checkpoints
```

## Runtime

The browser reads versioned tables from `experiments/results`. Live rollouts call the original Gymnasium tasks and the dispatch trainer through FastAPI. Training writes checkpoints under `runs/` and `runs/reference/`.

## Scientific constraints

The UI never invents benchmark numbers. Live curves come from the Python trainer.
