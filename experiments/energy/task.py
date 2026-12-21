import gymnasium as gym
import numpy as np


class Task(gym.Env):
    algorithms = ["SAC", "PPO"]
    action_space = gym.spaces.Box(-1, 1, (1,), np.float32)
    observation_space = gym.spaces.Box(0, 1, (3,), np.float32)
    baseline = np.array([0.0], np.float32)

    def reset(self, *, seed=None, options=None):
        super().reset(seed=seed)
        self.t = 0
        self.queue = 0.0
        self.link = self.np_random.random()
        return self.obs(), {}

    def obs(self):
        return np.array([self.queue / 3, self.link, self.t / 64], np.float32)

    def step(self, action):
        power = (float(action[0]) + 1) / 2
        backlog = self.queue + self.np_random.uniform(0, 1)
        sent = min(backlog, power * (0.6 + 1.4 * self.link))
        dropped = max(0, backlog - sent - 3)
        self.queue = min(3, backlog - sent)
        self.link = self.np_random.random()
        self.t += 1
        energy = power**2
        reward = sent - 0.6 * energy - 2 * dropped - 0.15 * self.queue
        return (
            self.obs(),
            reward,
            self.t >= 64,
            False,
            dict(energy=energy, dropped=dropped, sent=sent),
        )
