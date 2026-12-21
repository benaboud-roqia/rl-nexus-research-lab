import gymnasium as gym
import numpy as np


class Task(gym.Env):
    algorithms = ["DQN", "DoubleDQN"]
    action_space = gym.spaces.Discrete(3)
    observation_space = gym.spaces.Box(0, 1, (3,), np.float32)
    baseline = 1

    def reset(self, *, seed=None, options=None):
        super().reset(seed=seed)
        self.t = 0
        self.motion = self.last = 0.0
        return self.draw(), {}

    def draw(self):
        self.motion = 0.7 * self.motion + 0.3 * self.np_random.random()
        self.signal = np.clip(self.motion + self.np_random.normal(0, 0.08), 0, 1)
        return np.array([self.motion, self.last, self.t / 64], np.float32)

    def step(self, action):
        mode = int(action)
        noise = self.np_random.normal()
        if mode:
            self.last = np.clip(self.signal + noise * [0, 0.06, 0.015][mode], 0, 1)
        error = abs(self.last - self.signal)
        cost = [0, 0.035, 0.105][mode]
        self.t += 1
        return (
            self.draw(),
            -error - cost,
            self.t >= 64,
            False,
            dict(error=error, cost=cost, samples=int(mode > 0)),
        )
