"""Two workers independently choose one of two queues each tick."""

import argparse, json
from pathlib import Path
import numpy as np


def transition(state, actions, arrivals):
    # A single job cannot be served twice.
    served = np.minimum(state, np.bincount(actions, minlength=2))
    remaining = state - served + arrivals
    lost = np.maximum(remaining - 4, 0).sum()
    return (
        tuple(np.minimum(remaining, 4)),
        float(served.sum() - 2 * lost - 0.1 * remaining.sum()),
        int(lost),
        int(served.sum()),
    )


def episode(q, seed, epsilon=None, baseline=False):
    traffic = np.random.default_rng(seed)
    rng = np.random.default_rng(seed + 300000)
    state = (1, 1)
    totals = np.zeros(3)
    for t in range(64):
        actions = []
        for i in range(2):
            if baseline:
                action = i
            elif epsilon is not None and rng.random() < epsilon:
                action = rng.integers(2)
            else:
                action = q[i][state].argmax()
            actions.append(action)
        arrivals = traffic.binomial(2, [0.55, 0.25])
        nxt, reward, lost, done = transition(state, actions, arrivals)
        if epsilon is not None:
            for i, action in enumerate(actions):
                future = 0 if t == 63 else q[i][nxt].max()
                q[i][state][action] += 0.08 * (
                    reward + 0.9 * future - q[i][state][action]
                )
        totals += [reward, lost, done]
        state = nxt
    return totals


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--episodes", type=int, default=1500)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args()
    q = np.zeros((2, 5, 5, 2))
    for i in range(a.episodes):
        episode(q, 2 * (a.seed * 1000000 + i), max(0.03, 0.8 * (1 - i / a.episodes)))
    scores = {}
    for name in ["fixed", "IQL"]:
        rows = [episode(q, 2 * i + 1, baseline=name == "fixed") for i in range(100)]
        scores[name] = dict(
            zip(["return", "lost", "served"], np.mean(rows, 0).round(4).tolist())
        )
    out = Path("runs") / f"agents-{a.seed}"
    out.mkdir(parents=True, exist_ok=True)
    np.save(out / "policies.npy", q)
    report = json.dumps(dict(config=vars(a), scores=scores), indent=2)
    print(report)
    (out / "metrics.json").write_text(report)


if __name__ == "__main__":
    main()
