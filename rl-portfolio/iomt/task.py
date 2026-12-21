import gymnasium as gym
import numpy as np


class Task(gym.Env):
    algorithms = ["DQN", "PPO"]
    action_space = gym.spaces.Discrete(5)
    observation_space = gym.spaces.Box(0, 1, (3,), np.float32)
    baseline = 2
    thresholds = [0.25, 0.4, 0.55, 0.7, 0.85]

    def reset(self, *, seed=None, options=None):
        super().reset(seed=seed)
        self.t = 0
        self.activity = int(self.np_random.integers(2))
        self.previous = 0.55
        return self.draw(), {}

    def draw(self):
        rng = self.np_random
        self.activity ^= int(rng.random() < 0.09)
        self.event = rng.random() < 0.15
        self.score = np.clip(
            rng.normal(0.16 + 0.29 * self.activity + 0.43 * self.event, 0.12), 0, 1
        )
        return np.array([self.score, self.activity, self.previous], np.float32)

    def step(self, action):
        threshold = self.thresholds[int(action)]
        alarm = self.score >= threshold
        miss = int(self.event and not alarm)
        false = int(not self.event and alarm)
        reward = -4 * miss - false - 0.1 * abs(threshold - self.previous)
        info = dict(misses=miss, false_alarms=false, events=int(self.event))
        self.previous = threshold
        self.t += 1
        return self.draw(), reward, self.t >= 64, False, info
