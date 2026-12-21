"""Live laboratory sessions that execute the original Python experiments."""

from __future__ import annotations

import copy
import importlib
import threading
import time
import uuid
from pathlib import Path
from typing import Any

import numpy as np

from .config import settings
from .syspath import ensure_experiments_path
from .training import ALGORITHMS, SESSIONS

ensure_experiments_path()

LOCK = threading.Lock()
ENVS: dict[str, "LabEnv"] = {}
MODELS: dict[tuple[str, str, int], Any] = {}
PREPARE = {
    "status": "idle",
    "detail": "",
    "ready": [],
    "error": None,
}


def reference_dir() -> Path:
    path = Path(settings.nexus_runs_dir) / "reference"
    path.mkdir(parents=True, exist_ok=True)
    return path


def _as_float(value: Any) -> float:
    return float(np.asarray(value).reshape(-1)[0])


def jsonable(obj: Any) -> Any:
    if isinstance(obj, dict):
        return {str(k): jsonable(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [jsonable(v) for v in obj]
    if isinstance(obj, np.ndarray):
        return jsonable(obj.tolist())
    if isinstance(obj, np.generic):
        return obj.item()
    return obj


def find_checkpoint(project: str, algorithm: str, seed: int = 7) -> str | None:
    ref = _reference_checkpoint(project, algorithm, seed)
    if ref is not None:
        return str(ref)
    newest: Path | None = None
    newest_mtime = -1.0
    root = Path(settings.nexus_runs_dir)
    if not root.exists():
        return None
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        name = path.name
        matched = False
        if project == "agents" and algorithm == "IQL" and name == "policies.npy":
            matched = "agents" in path.as_posix()
        elif project == "reasoning" and name == f"{algorithm}.pt":
            matched = "reasoning" in path.as_posix()
        elif name == f"{algorithm}.zip" and project in path.as_posix():
            matched = True
        if matched and path.stat().st_mtime > newest_mtime:
            newest = path
            newest_mtime = path.stat().st_mtime
    if newest is not None:
        return str(newest)
    for session in SESSIONS.values():
        if (
            session.project == project
            and session.algorithm == algorithm
            and session.checkpoint
            and Path(session.checkpoint).exists()
        ):
            return session.checkpoint
    return None


def _reference_checkpoint(project: str, algorithm: str, seed: int) -> Path | None:
    base = reference_dir()
    if project == "agents":
        path = base / f"agents-{seed}" / "policies.npy"
        return path if path.exists() else None
    if project == "reasoning":
        path = base / f"reasoning-tiny-{seed}" / f"{algorithm}.pt"
        return path if path.exists() else None
    path = base / f"{project}-{seed}" / f"{algorithm}.zip"
    if path.exists():
        return path
    alt = base / f"{project}-{seed}" / algorithm
    return alt if alt.exists() else None


def list_checkpoints() -> dict[str, dict[str, str | None]]:
    out: dict[str, dict[str, str | None]] = {}
    for project, algorithms in ALGORITHMS.items():
        out[project] = {alg: find_checkpoint(project, alg) for alg in algorithms}
    return out


def _load_control_model(project: str, algorithm: str, checkpoint: str):
    from control import DoubleDQN
    from stable_baselines3 import DQN, PPO, SAC

    env = importlib.import_module(project + ".task").Task()
    cls = {"PPO": PPO, "SAC": SAC, "DQN": DQN, "DoubleDQN": DoubleDQN}[algorithm]
    return cls.load(checkpoint, env=env, device="cpu")


class LabEnv:
    def __init__(
        self,
        project: str,
        seed: int,
        policy: str,
        algorithm: str | None = None,
        checkpoint: str | None = None,
    ):
        if project not in {"iomt", "glove", "energy", "agents"}:
            raise ValueError("Unknown laboratory environment")
        self.id = uuid.uuid4().hex[:12]
        self.project = project
        self.seed = int(seed)
        self.policy = policy
        self.algorithm = algorithm or policy
        self.checkpoint = checkpoint
        self.model = None
        self.q = None
        self.t = 0
        self.done = False
        self.total = 0.0
        self.frames: list[dict] = []
        if project == "agents":
            self._reset_agents()
        else:
            self.env = importlib.import_module(project + ".task").Task()
            self.obs, _ = self.env.reset(seed=self.seed)
        if policy not in {"fixed", "manual"}:
            self._attach_policy(checkpoint)

    def _attach_policy(self, checkpoint: str | None):
        path = checkpoint or find_checkpoint(self.project, self.algorithm, 7)
        if path is None:
            raise FileNotFoundError(
                f"No trained {self.algorithm} checkpoint. Train it in this laboratory first."
            )
        self.checkpoint = path
        if self.project == "agents":
            self.q = np.load(path)
        else:
            self.model = _load_control_model(self.project, self.algorithm, path)

    def _reset_agents(self):
        self.traffic = np.random.default_rng(self.seed)
        self.rng = np.random.default_rng(self.seed + 300000)
        self.state = (1, 1)
        self.t = 0
        self.done = False

    def reset(self, seed: int | None = None):
        if seed is not None:
            self.seed = int(seed)
        self.t = 0
        self.done = False
        self.total = 0.0
        self.frames = []
        if self.project == "agents":
            self._reset_agents()
        else:
            self.obs, _ = self.env.reset(seed=self.seed)
        return self.snapshot()

    def snapshot(self) -> dict:
        if self.project == "agents":
            return jsonable({
                "project": self.project,
                "seed": self.seed,
                "policy": self.policy,
                "t": self.t,
                "done": self.done,
                "return": self.total,
                "queues": list(self.state),
                "checkpoint": self.checkpoint,
            })
        payload = {
            "project": self.project,
            "seed": self.seed,
            "policy": self.policy,
            "t": int(getattr(self.env, "t", self.t)),
            "done": self.done,
            "return": self.total,
            "obs": np.asarray(self.obs).tolist(),
            "checkpoint": self.checkpoint,
        }
        if self.project == "iomt":
            payload.update(
                score=float(self.env.score),
                activity=int(self.env.activity),
                event=bool(self.env.event),
                threshold=float(self.env.previous),
            )
        elif self.project == "glove":
            payload.update(
                motion=float(self.env.motion),
                signal=float(self.env.signal),
                last=float(self.env.last),
            )
        elif self.project == "energy":
            payload.update(
                queue=float(self.env.queue),
                link=float(self.env.link),
            )
        return jsonable(payload)

    def _choose_action(self, action: Any):
        if self.policy == "manual":
            if action is None:
                raise ValueError("Manual policy requires an action")
            return action
        if self.project == "agents":
            if self.policy == "fixed":
                return [0, 1]
            state = self.state
            return [int(self.q[i][state].argmax()) for i in range(2)]
        if self.policy == "fixed":
            return self.env.baseline
        predicted, _ = self.model.predict(self.obs, deterministic=True)
        return predicted

    def step(self, action: Any = None) -> dict:
        if self.done:
            self.reset(self.seed + 1)
        chosen = self._choose_action(action)
        if self.project == "agents":
            frame = self._step_agents(chosen)
        elif self.project == "iomt":
            frame = self._step_iomt(chosen)
        elif self.project == "glove":
            frame = self._step_glove(chosen)
        else:
            frame = self._step_energy(chosen)
        self.frames.append(frame)
        self.total += float(frame["reward"])
        self.t = int(frame["t"]) + 1
        self.done = bool(frame.get("done"))
        frame["return"] = self.total
        frame["session"] = self.id
        return jsonable(frame)

    def _step_iomt(self, action: Any) -> dict:
        score = float(self.env.score)
        activity = int(self.env.activity)
        event = bool(self.env.event)
        previous = float(self.env.previous)
        act = int(np.asarray(action).reshape(-1)[0])
        threshold = float(self.env.thresholds[act])
        alarm = score >= threshold
        self.obs, reward, end, cut, info = self.env.step(act)
        return {
            "t": int(self.env.t) - 1,
            "score": score,
            "activity": activity,
            "event": event,
            "threshold": threshold,
            "previous": previous,
            "alarm": bool(alarm),
            "miss": bool(info["misses"]),
            "falseAlarm": bool(info["false_alarms"]),
            "action": act,
            "reward": float(reward),
            "done": bool(end or cut),
            "obs": np.asarray(self.obs).tolist(),
        }

    def _step_glove(self, action: Any) -> dict:
        signal = float(self.env.signal)
        motion = float(self.env.motion)
        act = int(np.asarray(action).reshape(-1)[0])
        self.obs, reward, end, cut, info = self.env.step(act)
        last = float(self.env.last)
        return {
            "t": int(self.env.t) - 1,
            "motion": motion,
            "signal": signal,
            "last": last,
            "action": act,
            "error": float(info["error"]),
            "cost": float(info["cost"]),
            "sampled": bool(info["samples"]),
            "reward": float(reward),
            "done": bool(end or cut),
            "obs": np.asarray(self.obs).tolist(),
        }

    def _step_energy(self, action: Any) -> dict:
        queue = float(self.env.queue)
        link = float(self.env.link)
        if np.isscalar(action) or isinstance(action, (int, float)):
            act = np.array([float(action)], np.float32)
        else:
            act = np.asarray(action, np.float32).reshape(-1)
        power = (float(act[0]) + 1) / 2
        self.obs, reward, end, cut, info = self.env.step(act)
        return {
            "t": int(self.env.t) - 1,
            "queue": float(self.env.queue),
            "queue_before": queue,
            "link": link,
            "power": power,
            "sent": float(info["sent"]),
            "dropped": float(info["dropped"]),
            "energy": float(info["energy"]),
            "action": float(act[0]),
            "reward": float(reward),
            "done": bool(end or cut),
            "obs": np.asarray(self.obs).tolist(),
        }

    def _step_agents(self, action: Any) -> dict:
        from agents.train import transition

        if isinstance(action, (list, tuple, np.ndarray)):
            actions = [int(action[0]), int(action[1])]
        else:
            raise ValueError("Dispatch actions must be a pair")
        queues = list(self.state)
        arrivals = self.traffic.binomial(2, [0.55, 0.25])
        nxt, reward, lost, served = transition(self.state, actions, arrivals)
        frame = {
            "t": self.t,
            "queues": queues,
            "actions": actions,
            "arrivals": arrivals.tolist(),
            "reward": float(reward),
            "lost": int(lost),
            "served": int(served),
            "done": self.t >= 63,
        }
        self.state = nxt
        self.t += 1
        return frame


def start_env(
    project: str,
    seed: int = 100000,
    policy: str = "fixed",
    algorithm: str | None = None,
    checkpoint: str | None = None,
) -> dict:
    session = LabEnv(project, seed, policy, algorithm, checkpoint)
    with LOCK:
        ENVS[session.id] = session
    return jsonable({"id": session.id, **session.snapshot()})


def get_env(sid: str) -> LabEnv:
    session = ENVS.get(sid)
    if session is None:
        raise KeyError(sid)
    return session


def rollout(project: str, policy: str = "fixed", seed: int = 100000, algorithm: str | None = None) -> dict:
    session = LabEnv(project, seed, policy, algorithm)
    frames = [session.step() for _ in range(64)]
    return jsonable({
        "project": project,
        "policy": policy,
        "seed": seed,
        "return": session.total,
        "checkpoint": session.checkpoint,
        "frames": frames,
    })


def _train_tiny_reference(seed: int = 7) -> dict[str, str]:
    import torch
    from torch import nn
    from reasoning.train import Tiny, accuracy, optimize, split

    torch.set_num_threads(1)
    torch.manual_seed(seed)
    train, test = split()
    base = Tiny()
    lr = 0.001
    warm = torch.optim.Adam(base.parameters(), lr=lr)
    for _ in range(30):
        loss = nn.functional.cross_entropy(base(train), train.max(1).values)
        warm.zero_grad()
        loss.backward()
        warm.step()
    out = reference_dir() / f"reasoning-tiny-{seed}"
    out.mkdir(parents=True, exist_ok=True)
    scores = {}
    saved = {}
    for mode in ["warmup", "continued_SFT", "GRPO", "PPO"]:
        torch.manual_seed(seed)
        model = copy.deepcopy(base)
        if mode == "continued_SFT":
            opt = torch.optim.Adam(model.parameters(), lr=lr)
            for _ in range(600):
                x = train[torch.randint(len(train), (32,))]
                loss = nn.functional.cross_entropy(model(x), x.max(1).values)
                opt.zero_grad()
                loss.backward()
                opt.step()
        elif mode != "warmup":
            model = optimize(base, mode, train, 200, lr)
        scores[mode] = dict(
            train_accuracy=accuracy(model, train),
            test_accuracy=accuracy(model, test),
        )
        path = out / f"{mode}.pt"
        torch.save(model.state_dict(), path)
        saved[mode] = str(path)
        MODELS[("tiny", mode, seed)] = model.eval()
    (out / "metrics.json").write_text(
        __import__("json").dumps({"config": {"seed": seed, "steps": 200, "model": "tiny"}, "scores": scores}, indent=2),
        encoding="utf-8",
    )
    return saved


def load_reasoner(model_name: str, algorithm: str, seed: int = 7):
    key = (model_name, algorithm, seed)
    if key in MODELS:
        return MODELS[key]
    import torch
    from reasoning.train import Tiny

    if model_name == "tiny":
        path = find_checkpoint("reasoning", algorithm, seed)
        if path is None:
            _train_tiny_reference(seed)
            path = find_checkpoint("reasoning", algorithm, seed)
        model = Tiny()
        model.load_state_dict(torch.load(path, map_location="cpu"))
        model.eval()
        MODELS[key] = model
        return model
    if model_name != "distilgpt2":
        raise ValueError("Unknown reasoning model")
    try:
        from reasoning.train import Pretrained
    except Exception as exc:  # pragma: no cover
        raise RuntimeError("DistilGPT-2 requires transformers") from exc
    cache = reference_dir() / f"reasoning-distilgpt2-{seed}" / f"{algorithm}.pt"
    if not cache.exists():
        _train_distil_reference(seed)
    model = Pretrained("distilgpt2")
    model.load_state_dict(torch.load(cache, map_location="cpu"), strict=False)
    model.eval()
    MODELS[key] = model
    return model


def predict_reason(a: int, b: int, model_name: str = "tiny", algorithm: str = "GRPO", seed: int = 7) -> dict:
    import torch

    if a == b:
        raise ValueError("The original task uses two distinct digits")
    if not (0 <= a <= 9 and 0 <= b <= 9):
        raise ValueError("Digits must be in 0..9")
    model = load_reasoner(model_name, algorithm, seed)
    x = torch.tensor([[a, b]])
    with torch.no_grad():
        logits = model(x)[0]
        probs = torch.softmax(logits, dim=0)
        pred = int(probs.argmax().item())
    target = max(a, b)
    return {
        "a": a,
        "b": b,
        "model": model_name,
        "algorithm": algorithm,
        "seed": seed,
        "prediction": pred,
        "target": target,
        "reward": int(pred == target),
        "probabilities": [float(p) for p in probs.tolist()],
        "checkpoint": find_checkpoint("reasoning", algorithm, seed)
        if model_name == "tiny"
        else str(reference_dir() / f"reasoning-distilgpt2-{seed}" / f"{algorithm}.pt"),
    }


def _train_distil_reference(seed: int = 7):
    import torch
    from torch import nn
    from reasoning.train import Pretrained, accuracy, optimize, split

    torch.set_num_threads(1)
    torch.manual_seed(seed)
    train, test = split()
    base = Pretrained("distilgpt2")
    lr = 0.0001
    warm = torch.optim.Adam(base.parameters(), lr=lr)
    for _ in range(30):
        loss = nn.functional.cross_entropy(base(train), train.max(1).values)
        warm.zero_grad()
        loss.backward()
        warm.step()
    out = reference_dir() / f"reasoning-distilgpt2-{seed}"
    out.mkdir(parents=True, exist_ok=True)
    scores = {}
    for mode in ["warmup", "continued_SFT", "GRPO", "PPO"]:
        torch.manual_seed(seed)
        model = copy.deepcopy(base)
        tune_lr = lr / 10
        if mode == "continued_SFT":
            opt = torch.optim.Adam(model.parameters(), lr=tune_lr)
            for _ in range(600):
                x = train[torch.randint(len(train), (32,))]
                loss = nn.functional.cross_entropy(model(x), x.max(1).values)
                opt.zero_grad()
                loss.backward()
                opt.step()
        elif mode != "warmup":
            model = optimize(base, mode, train, 200, tune_lr)
        scores[mode] = dict(
            train_accuracy=accuracy(model, train),
            test_accuracy=accuracy(model, test),
        )
        torch.save(model.state_dict(), out / f"{mode}.pt")
        MODELS[("distilgpt2", mode, seed)] = model.eval()
    (out / "metrics.json").write_text(
        __import__("json").dumps({"config": {"seed": seed, "steps": 200, "model": "distilgpt2"}, "scores": scores}, indent=2),
        encoding="utf-8",
    )


def _train_control_reference(project: str, seed: int = 7):
    import torch
    from control import DoubleDQN, evaluate
    from stable_baselines3 import DQN, PPO, SAC
    from stable_baselines3.common.env_checker import check_env

    torch.set_num_threads(1)
    env = importlib.import_module(project + ".task").Task()
    check_env(env)
    out = reference_dir() / f"{project}-{seed}"
    out.mkdir(parents=True, exist_ok=True)
    scores = {"fixed": evaluate(env, None)}
    for name in env.algorithms:
        cls = {"PPO": PPO, "SAC": SAC, "DQN": DQN, "DoubleDQN": DoubleDQN}[name]
        if cls is PPO:
            params = dict(n_steps=128, n_epochs=5, learning_rate=0.001)
        else:
            params = dict(
                buffer_size=30000,
                learning_starts=128,
                train_freq=4,
                learning_rate=0.001,
            )
            if cls is SAC:
                params.update(ent_coef="auto_0.1")
            else:
                params.update(target_update_interval=256, exploration_fraction=0.5)
        model = cls(
            "MlpPolicy",
            env,
            seed=seed,
            device="cpu",
            policy_kwargs=dict(net_arch=[32, 32]),
            batch_size=64,
            **params,
        )
        model.learn(8192)
        model.save(out / name)
        scores[name] = evaluate(env, model)
        PREPARE["ready"].append(f"{project}:{name}")
    (out / "metrics.json").write_text(
        __import__("json").dumps({"config": {"task": project, "steps": 8192, "seed": seed}, "scores": scores}, indent=2),
        encoding="utf-8",
    )


def _train_agents_reference(seed: int = 7):
    from agents.train import episode

    q = np.zeros((2, 5, 5, 2))
    for i in range(1500):
        episode(q, 2 * (seed * 1000000 + i), max(0.03, 0.8 * (1 - i / 1500)))
    out = reference_dir() / f"agents-{seed}"
    out.mkdir(parents=True, exist_ok=True)
    np.save(out / "policies.npy", q)
    rows = [episode(q, 2 * i + 1) for i in range(100)]
    scores = {
        "IQL": dict(zip(["return", "lost", "served"], np.mean(rows, 0).round(4).tolist()))
    }
    (out / "metrics.json").write_text(
        __import__("json").dumps({"config": {"episodes": 1500, "seed": seed}, "scores": scores}, indent=2),
        encoding="utf-8",
    )
    PREPARE["ready"].append("agents:IQL")


def prepare_reference(seed: int = 7):
    PREPARE.update(status="running", detail="training tiny reasoning", error=None, ready=[])
    try:
        _train_tiny_reference(seed)
        PREPARE["ready"].append("reasoning:tiny")
        PREPARE["detail"] = "training DistilGPT-2 if available"
        try:
            _train_distil_reference(seed)
            PREPARE["ready"].append("reasoning:distilgpt2")
        except Exception as exc:
            PREPARE["detail"] = f"DistilGPT-2 skipped: {exc}"
        PREPARE["detail"] = "training IoMT"
        _train_control_reference("iomt", seed)
        PREPARE["detail"] = "training NeuroGlove"
        _train_control_reference("glove", seed)
        PREPARE["detail"] = "training dispatch"
        _train_agents_reference(seed)
        PREPARE["detail"] = "training radio power"
        _train_control_reference("energy", seed)
        PREPARE.update(status="ready", detail="reference seed 7 policies trained")
    except Exception as exc:
        PREPARE.update(status="failed", error=str(exc), detail="reference training failed")


def start_prepare(seed: int = 7) -> dict:
    with LOCK:
        if PREPARE["status"] == "running":
            return dict(PREPARE)
        missing = [
            f"{project}:{alg}"
            for project, algs in ALGORITHMS.items()
            if project != "reasoning"
            for alg in algs
            if find_checkpoint(project, alg, seed) is None
        ]
        if find_checkpoint("reasoning", "GRPO", seed) is None:
            missing.append("reasoning:GRPO")
        if not missing and PREPARE["status"] != "failed":
            PREPARE.update(status="ready", detail="checkpoints already present")
            return dict(PREPARE)
        PREPARE.update(status="running", detail="starting", error=None)
        thread = threading.Thread(target=prepare_reference, args=(seed,), daemon=True)
        thread.start()
    return dict(PREPARE)


def prepare_status() -> dict:
    payload = dict(PREPARE)
    payload["checkpoints"] = list_checkpoints()
    payload["elapsed_hint_s"] = round(time.time(), 2)
    return payload
