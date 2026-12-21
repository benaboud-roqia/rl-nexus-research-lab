from __future__ import annotations

import json
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import PlainTextResponse, Response
from pydantic import BaseModel, Field

from .config import settings
from .db import Experiment, SessionLocal
from .exporting import csv_results, latex_table, notebook, pdf_report
from .hardware import snapshot
from .iomt_eval import evaluate_table
from .lab import (
    get_env,
    list_checkpoints,
    predict_reason,
    prepare_status,
    rollout,
    start_env,
    start_prepare,
)
from .nexa import chat
from .results import catalog, dashboard_stats, load_run
from .training import (
    ALGORITHMS,
    evaluate_checkpoint,
    list_sessions,
    pause_session,
    relevant_hyperparams,
    resume_session,
    serialize,
    start_session,
    stop_session,
    stream_session,
    SESSIONS,
)

app = FastAPI(
    title="RL Nexus Research Lab",
    description="Interactive reinforcement learning laboratory. Measured results only.",
    version="1.0.0",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_list + ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class TrainRequest(BaseModel):
    project: str
    algorithm: str
    seed: int = 7
    timesteps: int = 2048
    learning_rate: float = 0.001
    gamma: float = 0.99
    epsilon: float = 0.5
    batch_size: int = 64
    buffer_size: int = 30000
    clip_range: float = 0.2
    ent_coef: float | str = 0.0
    target_update_interval: int = 256
    device: str = "cpu"
    model: str = "tiny"


class ChatRequest(BaseModel):
    message: str
    language: str = "en"
    history: list[dict] = Field(default_factory=list)


class EvalRequest(BaseModel):
    project: str
    algorithm: str
    checkpoint: str
    seed: int = 7


class EnvStartRequest(BaseModel):
    project: str
    seed: int = 100000
    policy: str = "fixed"
    algorithm: str | None = None
    checkpoint: str | None = None


class EnvStepRequest(BaseModel):
    action: int | float | list[int] | None = None


class EnvResetRequest(BaseModel):
    seed: int | None = None


class ReasonRequest(BaseModel):
    a: int
    b: int
    model: str = "tiny"
    algorithm: str = "GRPO"
    seed: int = 7


@app.get("/api/health")
def health():
    return {
        "ok": True,
        "service": "rl-nexus",
        "mode_support": ["research"],
        "device_default": settings.nexus_default_device,
    }


@app.get("/api/hardware")
def hardware():
    return snapshot()


@app.get("/api/results")
def results():
    return catalog()


@app.get("/api/results/{task}/{seed}")
def result_seed(task: str, seed: int):
    payload = load_run(task, seed)
    if payload is None:
        raise HTTPException(404, "No versioned run for that task and seed")
    return payload


@app.get("/api/dashboard")
def dashboard():
    db = SessionLocal()
    try:
        live = db.query(Experiment).count()
        active = [s for s in list_sessions() if s["status"] in {"running", "paused"}]
        history = [
            {
                "session_id": r.session_id,
                "project": r.project,
                "algorithm": r.algorithm,
                "seed": r.seed,
                "status": r.status,
                "duration_s": r.duration_s,
            }
            for r in db.query(Experiment).order_by(Experiment.id.desc()).limit(40)
        ]
    finally:
        db.close()
    stats = dashboard_stats()
    stats.update(
        {
            "tracked_sessions": live,
            "active_training_sessions": len(active),
            "history": history,
            "hardware": snapshot(),
            "reproducibility": {
                "seeds": [7, 42, 91],
                "evaluation": "control tasks: 16 matched episodes, seeds 100000-100015; agents: 100 greedy odd-seed episodes",
                "status": "reference tables versioned in experiments/results",
            },
        }
    )
    return stats


@app.get("/api/algorithms")
def algorithms():
    return {
        project: {
            "algorithms": algs,
            "hyperparams": {a: relevant_hyperparams(a) for a in algs},
        }
        for project, algs in ALGORITHMS.items()
    }


@app.post("/api/train/start")
def train_start(req: TrainRequest):
    try:
        session = start_session(req.project, req.algorithm, req.model_dump())
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
    return serialize(session)


@app.post("/api/train/{sid}/pause")
def train_pause(sid: str):
    if sid not in SESSIONS:
        raise HTTPException(404, "Unknown session")
    return serialize(pause_session(sid))


@app.post("/api/train/{sid}/resume")
def train_resume(sid: str):
    if sid not in SESSIONS:
        raise HTTPException(404, "Unknown session")
    return serialize(resume_session(sid))


@app.post("/api/train/{sid}/stop")
def train_stop(sid: str):
    if sid not in SESSIONS:
        raise HTTPException(404, "Unknown session")
    return serialize(stop_session(sid))


@app.get("/api/train/{sid}")
def train_status(sid: str):
    if sid not in SESSIONS:
        raise HTTPException(404, "Unknown session")
    s = SESSIONS[sid]
    return {**serialize(s), "metrics": s.metrics[-200:]}


@app.get("/api/train")
def train_list():
    return list_sessions()


@app.post("/api/evaluate")
def evaluate(req: EvalRequest):
    path = Path(req.checkpoint)
    if not path.exists() and not Path(str(path) + ".zip").exists():
        raise HTTPException(404, "Checkpoint not found")
    ckpt = req.checkpoint if path.exists() else req.checkpoint
    try:
        return evaluate_checkpoint(req.project, req.algorithm, ckpt, req.seed)
    except Exception as exc:
        raise HTTPException(400, str(exc)) from exc


@app.get("/api/replay/{project}")
def replay(project: str, policy: str = "fixed", seed: int = 100000, algorithm: str | None = None):
    if project not in {"iomt", "glove", "energy", "agents"}:
        raise HTTPException(400, "Replay is defined for control and dispatch tasks")
    try:
        return rollout(project, policy, seed, algorithm)
    except FileNotFoundError as exc:
        raise HTTPException(409, str(exc)) from exc
    except Exception as exc:
        raise HTTPException(400, str(exc)) from exc


@app.get("/api/checkpoints")
def checkpoints():
    return list_checkpoints()


@app.post("/api/lab/prepare")
def lab_prepare(seed: int = 7):
    return start_prepare(seed)


@app.get("/api/lab/status")
def lab_status():
    return prepare_status()


@app.post("/api/env/start")
def env_start(req: EnvStartRequest):
    try:
        return start_env(req.project, req.seed, req.policy, req.algorithm, req.checkpoint)
    except FileNotFoundError as exc:
        raise HTTPException(409, str(exc)) from exc
    except Exception as exc:
        raise HTTPException(400, str(exc)) from exc


@app.post("/api/env/{sid}/step")
def env_step(sid: str, req: EnvStepRequest):
    try:
        return get_env(sid).step(req.action)
    except KeyError as exc:
        raise HTTPException(404, "Unknown environment session") from exc
    except Exception as exc:
        raise HTTPException(400, str(exc)) from exc


@app.post("/api/env/{sid}/reset")
def env_reset(sid: str, req: EnvResetRequest):
    try:
        return get_env(sid).reset(req.seed)
    except KeyError as exc:
        raise HTTPException(404, "Unknown environment session") from exc


@app.get("/api/env/{sid}")
def env_status(sid: str):
    try:
        session = get_env(sid)
    except KeyError as exc:
        raise HTTPException(404, "Unknown environment session") from exc
    return {"id": session.id, **session.snapshot(), "frames": session.frames[-80:]}


@app.post("/api/reasoning/predict")
def reasoning_predict(req: ReasonRequest):
    try:
        return predict_reason(req.a, req.b, req.model, req.algorithm, req.seed)
    except FileNotFoundError as exc:
        raise HTTPException(409, str(exc)) from exc
    except Exception as exc:
        raise HTTPException(400, str(exc)) from exc


@app.post("/api/iomt/import")
async def iomt_import(file: UploadFile = File(...), threshold: float = 0.55):
    raw = await file.read()
    try:
        return evaluate_table(raw, threshold)
    except Exception as exc:
        raise HTTPException(400, str(exc)) from exc


@app.post("/api/nexa/chat")
async def nexa_chat(req: ChatRequest):
    return await chat(req.message, req.language, req.history)


@app.get("/api/export/csv")
def export_csv(task: str | None = None):
    return PlainTextResponse(
        csv_results(task),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=rl-nexus-results.csv"},
    )


@app.get("/api/export/json")
def export_json(task: str | None = None):
    data = catalog() if task is None else {task: catalog().get(task)}
    return data


@app.get("/api/export/latex")
def export_latex(task: str = "iomt"):
    return PlainTextResponse(latex_table(task), media_type="text/plain")


@app.get("/api/export/notebook")
def export_notebook(task: str = "iomt"):
    return notebook(task)


@app.get("/api/export/pdf")
def export_pdf(task: str | None = None):
    return Response(
        pdf_report(task),
        media_type="application/pdf",
        headers={"Content-Disposition": "attachment; filename=rl-nexus-report.pdf"},
    )


@app.websocket("/ws/training/{sid}")
async def ws_training(websocket: WebSocket, sid: str):
    await websocket.accept()
    try:
        await stream_session(sid, websocket)
    except WebSocketDisconnect:
        return


@app.get("/api/source")
def source_index():
    root = Path(settings.nexus_experiments_dir)
    files = [
        str(p.relative_to(root)).replace("\\", "/")
        for p in root.rglob("*")
        if p.is_file() and p.suffix in {".py", ".md", ".json", ".txt"}
    ]
    return {"root": "experiments", "files": files}


@app.get("/api/source/file")
def source_file(path: str):
    root = Path(settings.nexus_experiments_dir).resolve()
    target = (root / path).resolve()
    if root not in target.parents and target != root:
        raise HTTPException(400, "Invalid path")
    if not target.exists() or not target.is_file():
        raise HTTPException(404, "File not found")
    return PlainTextResponse(target.read_text(encoding="utf-8"))
