"""Training that wraps the original experiment code."""

from __future__ import annotations

import asyncio
import json
import threading
import time
import uuid
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import numpy as np

from .config import settings
from .db import Experiment, SessionLocal
from .syspath import ensure_experiments_path

ensure_experiments_path()


ALGORITHMS = {
    "reasoning": ["GRPO", "PPO", "continued_SFT", "warmup"],
    "iomt": ["DQN", "PPO"],
    "glove": ["DQN", "DoubleDQN"],
    "agents": ["IQL"],
    "energy": ["SAC", "PPO"],
}

HYPERPARAMS = {
    "DQN": [
        "learning_rate",
        "gamma",
        "epsilon",
        "batch_size",
        "buffer_size",
        "timesteps",
        "seed",
        "target_update_interval",
    ],
    "DoubleDQN": [
        "learning_rate",
        "gamma",
        "epsilon",
        "batch_size",
        "buffer_size",
        "timesteps",
        "seed",
        "target_update_interval",
    ],
    "PPO": [
        "learning_rate",
        "gamma",
        "batch_size",
        "timesteps",
        "seed",
        "clip_range",
        "ent_coef",
    ],
    "SAC": [
        "learning_rate",
        "gamma",
        "batch_size",
        "buffer_size",
        "timesteps",
        "seed",
        "ent_coef",
    ],
    "GRPO": ["learning_rate", "timesteps", "seed", "clip_range"],
    "continued_SFT": ["learning_rate", "timesteps", "seed"],
    "warmup": ["learning_rate", "seed"],
    "IQL": ["learning_rate", "gamma", "epsilon", "timesteps", "seed"],
}


@dataclass
class Session:
    id: str
    project: str
    algorithm: str
    config: dict
    status: str = "queued"
    metrics: list[dict] = field(default_factory=list)
    latest: dict = field(default_factory=dict)
    error: str | None = None
    started: float = field(default_factory=time.time)
    pause: threading.Event = field(default_factory=threading.Event)
    stop: threading.Event = field(default_factory=threading.Event)
    thread: threading.Thread | None = None
    checkpoint: str | None = None

    def __post_init__(self):
        self.pause.set()

    def emit(self, payload: dict):
        payload = {"t": time.time() - self.started, **payload}
        self.metrics.append(payload)
        self.latest = payload

    def wait_if_paused(self):
        while not self.pause.is_set():
            if self.stop.is_set():
                return
            time.sleep(0.05)


SESSIONS: dict[str, Session] = {}
LOCK = threading.Lock()


def relevant_hyperparams(algorithm: str) -> list[str]:
    return HYPERPARAMS.get(algorithm, ["learning_rate", "timesteps", "seed"])


def list_sessions() -> list[dict]:
    return [serialize(s) for s in SESSIONS.values()]


def serialize(s: Session) -> dict:
    return {
        "id": s.id,
        "project": s.project,
        "algorithm": s.algorithm,
        "config": s.config,
        "status": s.status,
        "latest": s.latest,
        "error": s.error,
        "elapsed_s": round(time.time() - s.started, 2),
        "points": len(s.metrics),
        "checkpoint": s.checkpoint,
        "hyperparams": relevant_hyperparams(s.algorithm),
    }


def _persist(session: Session):
    db = SessionLocal()
    try:
        row = db.query(Experiment).filter_by(session_id=session.id).one_or_none()
        if row is None:
            row = Experiment(session_id=session.id)
            db.add(row)
        row.project = session.project
        row.algorithm = session.algorithm
        row.seed = int(session.config.get("seed", 7))
        row.status = session.status
        row.mode = "research"
        row.config_json = json.dumps(session.config)
        row.metrics_json = json.dumps(
            {"latest": session.latest, "history": session.metrics[-400:]}
        )
        row.duration_s = time.time() - session.started
        db.commit()
    finally:
        db.close()


def start_session(project: str, algorithm: str, config: dict) -> Session:
    if project not in ALGORITHMS:
        raise ValueError(f"Unknown project {project}")
    if algorithm not in ALGORITHMS[project]:
        raise ValueError(f"{algorithm} is not used in {project}")
    sid = uuid.uuid4().hex[:12]
    session = Session(id=sid, project=project, algorithm=algorithm, config=config)
    with LOCK:
        SESSIONS[sid] = session
    thread = threading.Thread(target=_run, args=(session,), daemon=True)
    session.thread = thread
    session.status = "running"
    thread.start()
    _persist(session)
    return session


def pause_session(sid: str) -> Session:
    s = SESSIONS[sid]
    s.pause.clear()
    s.status = "paused"
    _persist(s)
    return s


def resume_session(sid: str) -> Session:
    s = SESSIONS[sid]
    s.pause.set()
    s.status = "running"
    _persist(s)
    return s


def stop_session(sid: str) -> Session:
    s = SESSIONS[sid]
    s.stop.set()
    s.pause.set()
    s.status = "stopped"
    _persist(s)
    return s


def _run(session: Session):
    try:
        if session.project == "reasoning":
            _train_reasoning(session)
        elif session.project == "agents":
            _train_agents(session)
        else:
            _train_control(session)
        if session.stop.is_set():
            session.status = "stopped"
        else:
            session.status = "completed"
    except Exception as exc:  # pragma: no cover
        session.status = "failed"
        session.error = str(exc)
        session.emit({"event": "error", "message": str(exc)})
    finally:
        _persist(session)


def _device(config: dict) -> str:
    requested = config.get("device", settings.nexus_default_device)
    try:
        import torch

        if requested == "cuda" and torch.cuda.is_available():
            return "cuda"
    except Exception:
        pass
    return "cpu"


def _train_control(session: Session):
    import importlib
    import torch
    from stable_baselines3 import DQN, PPO, SAC
    from stable_baselines3.common.callbacks import BaseCallback
    from stable_baselines3.common.env_checker import check_env
    from control import DoubleDQN, evaluate

    torch.set_num_threads(1)
    cfg = session.config
    seed = int(cfg.get("seed", 7))
    steps = int(cfg.get("timesteps", 2048))
    lr = float(cfg.get("learning_rate", 0.001))
    gamma = float(cfg.get("gamma", 0.99))
    batch = int(cfg.get("batch_size", 64))
    env = importlib.import_module(session.project + ".task").Task()
    check_env(env)
    name = session.algorithm
    cls = {"PPO": PPO, "SAC": SAC, "DQN": DQN, "DoubleDQN": DoubleDQN}[name]
    if cls is PPO:
        params = dict(
            n_steps=128,
            n_epochs=5,
            learning_rate=lr,
            gamma=gamma,
            clip_range=float(cfg.get("clip_range", 0.2)),
            ent_coef=float(cfg.get("ent_coef", 0.0)),
        )
    else:
        params = dict(
            buffer_size=int(cfg.get("buffer_size", 30000)),
            learning_starts=128,
            train_freq=4,
            learning_rate=lr,
            gamma=gamma,
            batch_size=batch,
        )
        if cls is SAC:
            ent = cfg.get("ent_coef", "auto_0.1")
            params.update(ent_coef=ent if isinstance(ent, str) else float(ent))
        else:
            params.update(
                target_update_interval=int(cfg.get("target_update_interval", 256)),
                exploration_fraction=float(cfg.get("epsilon", 0.5)),
                batch_size=batch,
            )

    class Stream(BaseCallback):
        def _on_step(self) -> bool:
            session.wait_if_paused()
            if session.stop.is_set():
                return False
            if self.n_calls % 64 == 0:
                rewards = self.locals.get("rewards")
                infos = self.locals.get("infos") or [{}]
                info = infos[0] if infos else {}
                session.emit(
                    {
                        "event": "step",
                        "step": int(self.num_timesteps),
                        "reward": float(rewards[0]) if rewards is not None else None,
                        "info": {k: float(v) for k, v in info.items() if np.isscalar(v)},
                    }
                )
            return True

    model = cls(
        "MlpPolicy",
        env,
        seed=seed,
        device=_device(cfg),
        policy_kwargs=dict(net_arch=[32, 32]),
        **params,
    )
    session.emit({"event": "start", "steps": steps, "device": _device(cfg)})
    model.learn(steps, callback=Stream())
    out = Path(settings.nexus_runs_dir) / f"{session.project}-{seed}-{session.id}"
    out.mkdir(parents=True, exist_ok=True)
    ckpt = out / name
    model.save(ckpt)
    session.checkpoint = str(ckpt) + ".zip"
    scores = evaluate(env, model)
    baseline = evaluate(env, None)
    report = {"config": cfg, "scores": {"fixed": baseline, name: scores}}
    (out / "metrics.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    session.emit({"event": "eval", "scores": report["scores"]})


def _train_agents(session: Session):
    from agents.train import episode

    cfg = session.config
    seed = int(cfg.get("seed", 7))
    episodes = int(cfg.get("timesteps", 400))
    lr = float(cfg.get("learning_rate", 0.08))
    gamma = float(cfg.get("gamma", 0.9))
    q = np.zeros((2, 5, 5, 2))
    session.emit({"event": "start", "episodes": episodes})
    # Local copy of the original update so lr/gamma can be edited without rewriting agents/train.py.
    for i in range(episodes):
        session.wait_if_paused()
        if session.stop.is_set():
            return
        eps = max(0.03, float(cfg.get("epsilon", 0.8)) * (1 - i / max(episodes, 1)))
        totals = _iql_episode(q, 2 * (seed * 1000000 + i), eps, lr, gamma)
        if i % 10 == 0 or i == episodes - 1:
            session.emit(
                {
                    "event": "episode",
                    "episode": i + 1,
                    "return": float(totals[0]),
                    "lost": float(totals[1]),
                    "served": float(totals[2]),
                    "epsilon": eps,
                }
            )
    rows = [episode(q, 2 * i + 1) for i in range(100)]
    scores = {
        "IQL": dict(
            zip(["return", "lost", "served"], np.mean(rows, 0).round(4).tolist())
        )
    }
    out = Path(settings.nexus_runs_dir) / f"agents-{seed}-{session.id}"
    out.mkdir(parents=True, exist_ok=True)
    np.save(out / "policies.npy", q)
    session.checkpoint = str(out / "policies.npy")
    (out / "metrics.json").write_text(
        json.dumps({"config": cfg, "scores": scores}, indent=2), encoding="utf-8"
    )
    session.emit({"event": "eval", "scores": scores, "q_tables": q.tolist()})


def _iql_episode(q, seed, epsilon, lr, gamma):
    from agents.train import transition

    traffic = np.random.default_rng(seed)
    rng = np.random.default_rng(seed + 300000)
    state = (1, 1)
    totals = np.zeros(3)
    for t in range(64):
        actions = []
        for i in range(2):
            if rng.random() < epsilon:
                action = int(rng.integers(2))
            else:
                action = int(q[i][state].argmax())
            actions.append(action)
        arrivals = traffic.binomial(2, [0.55, 0.25])
        nxt, reward, lost, done = transition(state, actions, arrivals)
        for i, action in enumerate(actions):
            future = 0 if t == 63 else q[i][nxt].max()
            q[i][state][action] += lr * (reward + gamma * future - q[i][state][action])
        totals += [reward, lost, done]
        state = nxt
    return totals


def _train_reasoning(session: Session):
    import copy
    import torch
    from torch import nn
    from torch.distributions import Categorical
    from reasoning.train import Tiny, accuracy, split

    cfg = session.config
    seed = int(cfg.get("seed", 7))
    steps = int(cfg.get("timesteps", 40))
    lr = float(cfg.get("learning_rate", 0.001))
    clip = float(cfg.get("clip_range", 0.2))
    torch.set_num_threads(1)
    torch.manual_seed(seed)
    train, test = split()
    base = Tiny()
    warm = torch.optim.Adam(base.parameters(), lr=lr)
    for i in range(30):
        session.wait_if_paused()
        if session.stop.is_set():
            return
        loss = nn.functional.cross_entropy(base(train), train.max(1).values)
        warm.zero_grad()
        loss.backward()
        warm.step()
        if i % 5 == 0:
            session.emit(
                {
                    "event": "warmup",
                    "step": i,
                    "loss": float(loss.item()),
                    "train_accuracy": accuracy(base, train),
                }
            )
    mode = session.algorithm
    model = copy.deepcopy(base)
    if mode == "warmup":
        pass
    elif mode == "continued_SFT":
        opt = torch.optim.Adam(model.parameters(), lr=lr)
        for i in range(steps * 3):
            session.wait_if_paused()
            if session.stop.is_set():
                return
            x = train[torch.randint(len(train), (32,))]
            loss = nn.functional.cross_entropy(model(x), x.max(1).values)
            opt.zero_grad()
            loss.backward()
            opt.step()
            if i % 10 == 0:
                session.emit(
                    {
                        "event": "sft",
                        "step": i,
                        "loss": float(loss.item()),
                        "train_accuracy": accuracy(model, train),
                    }
                )
    else:
        model = _optimize_stream(session, base, mode, train, steps, lr, clip)
    scores = {
        mode: dict(
            train_accuracy=accuracy(model, train), test_accuracy=accuracy(model, test)
        )
    }
    out = Path(settings.nexus_runs_dir) / f"reasoning-tiny-{seed}-{session.id}"
    out.mkdir(parents=True, exist_ok=True)
    torch.save(model.state_dict(), out / f"{mode}.pt")
    session.checkpoint = str(out / f"{mode}.pt")
    (out / "metrics.json").write_text(
        json.dumps({"config": cfg, "scores": scores}, indent=2), encoding="utf-8"
    )
    session.emit({"event": "eval", "scores": scores})


def _optimize_stream(session, base, mode, train, steps, lr, clip):
    import copy
    import torch
    from torch import nn
    from torch.distributions import Categorical

    policy = copy.deepcopy(base)
    critic = nn.Sequential(nn.Linear(20, 32), nn.Tanh(), nn.Linear(32, 1))
    opt = torch.optim.Adam(policy.parameters(), lr=lr)
    fit = torch.optim.Adam(critic.parameters(), lr=0.01)
    lo, hi = 1 - clip, 1 + clip
    for step in range(steps):
        session.wait_if_paused()
        if session.stop.is_set():
            return policy
        x = train[torch.randint(len(train), (32,))]
        features = nn.functional.one_hot(x, 10).float().flatten(1)
        with torch.no_grad():
            old = Categorical(logits=policy(x))
            reference = Categorical(logits=base(x))
            action = old.sample((8,))
            reward = (action == x.max(1).values).float()
            if mode == "GRPO":
                advantage = (reward - reward.mean(0)) / (
                    reward.std(0, unbiased=False) + 1e-6
                )
            else:
                advantage = reward - critic(features).flatten()
        value_loss_v = None
        kl_v = None
        loss_v = None
        for _ in range(3):
            current = Categorical(logits=policy(x))
            ratio = (current.log_prob(action) - old.log_prob(action)).exp()
            surrogate = torch.minimum(ratio * advantage, ratio.clamp(lo, hi) * advantage)
            kl = torch.distributions.kl_divergence(current, reference).mean()
            loss = -surrogate.mean() + 0.02 * kl
            opt.zero_grad()
            loss.backward()
            nn.utils.clip_grad_norm_(policy.parameters(), 1.0)
            opt.step()
            if mode == "PPO":
                value_loss = (critic(features).flatten() - reward.mean(0)).square().mean()
                fit.zero_grad()
                value_loss.backward()
                fit.step()
                value_loss_v = float(value_loss.item())
            kl_v = float(kl.item())
            loss_v = float(loss.item())
        session.emit(
            {
                "event": "rl",
                "step": step,
                "policy_loss": loss_v,
                "value_loss": value_loss_v,
                "kl": kl_v,
                "mean_reward": float(reward.mean().item()),
                "reward_std": float(reward.std(unbiased=False).item()),
            }
        )
    return policy


def evaluate_checkpoint(project: str, algorithm: str, checkpoint: str, seed: int = 7):
    ensure_experiments_path()
    if project == "agents":
        from agents.train import episode

        q = np.load(checkpoint)
        rows = [episode(q, 2 * i + 1) for i in range(16)]
        return {
            "IQL": dict(
                zip(["return", "lost", "served"], np.mean(rows, 0).round(4).tolist())
            )
        }
    if project == "reasoning":
        import torch
        from reasoning.train import Tiny, accuracy, split

        train, test = split()
        model = Tiny()
        model.load_state_dict(torch.load(checkpoint, map_location="cpu"))
        model.eval()
        return {
            algorithm: dict(
                train_accuracy=accuracy(model, train),
                test_accuracy=accuracy(model, test),
            )
        }
    import importlib
    from stable_baselines3 import DQN, PPO, SAC
    from control import DoubleDQN, evaluate

    env = importlib.import_module(project + ".task").Task()
    cls = {"PPO": PPO, "SAC": SAC, "DQN": DQN, "DoubleDQN": DoubleDQN}[algorithm]
    model = cls.load(checkpoint, env=env, device="cpu")
    return {"fixed": evaluate(env, None), algorithm: evaluate(env, model)}


def replay_episode(project: str, policy: str = "fixed", seed: int = 100000) -> dict:
    ensure_experiments_path()
    frames = []
    if project == "agents":
        from agents.train import transition

        traffic = np.random.default_rng(seed)
        state = (1, 1)
        total = 0.0
        for t in range(64):
            actions = [0, 1] if policy == "fixed" else [0, 1]
            arrivals = traffic.binomial(2, [0.55, 0.25])
            nxt, reward, lost, served = transition(state, actions, arrivals)
            total += reward
            frames.append(
                {
                    "t": t,
                    "state": list(state),
                    "actions": actions,
                    "arrivals": arrivals.tolist(),
                    "reward": reward,
                    "lost": lost,
                    "served": served,
                }
            )
            state = nxt
        return {"project": project, "policy": policy, "return": total, "frames": frames}

    import importlib

    env = importlib.import_module(project + ".task").Task()
    obs, _ = env.reset(seed=seed)
    total = 0.0
    for t in range(64):
        action = env.baseline
        obs, reward, end, cut, info = env.step(action)
        total += float(reward)
        frames.append(
            {
                "t": t,
                "obs": np.asarray(obs).tolist(),
                "action": np.asarray(action).tolist()
                if not np.isscalar(action)
                else int(action)
                if not isinstance(action, np.ndarray)
                else action.tolist(),
                "reward": float(reward),
                "info": {k: float(v) for k, v in info.items()},
            }
        )
        if end or cut:
            break
    return {"project": project, "policy": "fixed", "return": total, "frames": frames}


async def stream_session(sid: str, websocket):
    last = 0
    while True:
        session = SESSIONS.get(sid)
        if session is None:
            await websocket.send_json({"event": "missing"})
            return
        if last < len(session.metrics):
            for point in session.metrics[last:]:
                await websocket.send_json(point)
            last = len(session.metrics)
        await websocket.send_json({"event": "status", **serialize(session)})
        if session.status in {"completed", "failed", "stopped"} and last >= len(
            session.metrics
        ):
            return
        await asyncio.sleep(0.25)
