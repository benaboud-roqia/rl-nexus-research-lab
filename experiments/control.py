"""Run a paired comparison on the same simulated scenarios."""

import argparse, json, importlib
from pathlib import Path
import torch
import numpy as np
from stable_baselines3 import DQN, PPO, SAC
from stable_baselines3.common.env_checker import check_env


class DoubleDQN(DQN):
    def train(self, gradient_steps, batch_size=32):
        self.policy.set_training_mode(True)
        self._update_learning_rate(self.policy.optimizer)
        for _ in range(gradient_steps):
            b = self.replay_buffer.sample(batch_size, env=self._vec_normalize_env)
            with torch.no_grad():
                # Separate action selection from evaluation.
                choice = self.q_net(b.next_observations).argmax(1, keepdim=True)
                future = self.q_net_target(b.next_observations).gather(1, choice)
                target = b.rewards + self.gamma * (1 - b.dones) * future
            prediction = self.q_net(b.observations).gather(1, b.actions.long())
            loss = torch.nn.functional.smooth_l1_loss(prediction, target)
            self.policy.optimizer.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(self.policy.parameters(), self.max_grad_norm)
            self.policy.optimizer.step()
            self._n_updates += 1


def evaluate(env, model, episodes=16):
    totals = []
    for i in range(episodes):
        obs, _ = env.reset(seed=100000 + i)
        row = {"return": 0.0}
        while True:
            action = (
                env.baseline
                if model is None
                else model.predict(obs, deterministic=True)[0]
            )
            obs, r, end, cut, info = env.step(action)
            row["return"] += r
            for k, v in info.items():
                row[k] = row.get(k, 0) + v
            if end or cut:
                break
        totals.append(row)
    return {k: round(float(np.mean([x[k] for x in totals])), 5) for k in row}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("task", choices=["energy", "glove", "iomt"])
    p.add_argument("--steps", type=int, default=8192)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args()
    torch.set_num_threads(1)
    env = importlib.import_module(a.task + ".task").Task()
    check_env(env)
    scores = {"fixed": evaluate(env, None)}
    out = Path("runs") / f"{a.task}-{a.seed}"
    out.mkdir(parents=True, exist_ok=True)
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
            seed=a.seed,
            device="cpu",
            policy_kwargs=dict(net_arch=[32, 32]),
            batch_size=64,
            **params,
        )
        model.learn(a.steps)
        model.save(out / name)
        scores[name] = evaluate(env, model)
    report = json.dumps(dict(config=vars(a), scores=scores), indent=2)
    print(report)
    (out / "metrics.json").write_text(report)


if __name__ == "__main__":
    main()
