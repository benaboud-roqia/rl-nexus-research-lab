import unittest
import numpy as np
import torch
from agents.train import transition, episode
from reasoning.train import Tiny, split, optimize
from iomt.task import Task as Detector
from glove.task import Task as Glove
from energy.task import Task as Radio
from control import DoubleDQN, evaluate
from stable_baselines3.common.env_checker import check_env


class Tests(unittest.TestCase):
    def setUp(self):
        torch.set_num_threads(1)
        torch.manual_seed(7)

    def test_environment_contracts(self):
        for cls in [Detector, Glove, Radio]:
            check_env(cls())
            self.assertEqual(evaluate(cls(), None, 2), evaluate(cls(), None, 2))

    def test_missed_event(self):
        env = Detector()
        env.reset(seed=0)
        env.score, env.event = 0.5, True
        _, reward, _, _, info = env.step(2)
        self.assertEqual((reward, info["misses"]), (-4, 1))

    def test_hold(self):
        env = Glove()
        env.reset(seed=0)
        obs, _, _, _, info = env.step(0)
        self.assertEqual((obs[1], info["cost"]), (0, 0))

    def test_no_power(self):
        env = Radio()
        env.reset(seed=0)
        _, _, _, _, info = env.step([-1.0])
        self.assertEqual(info["sent"], 0)

    def test_double_update(self):
        m = DoubleDQN(
            "MlpPolicy",
            Glove(),
            buffer_size=64,
            learning_starts=4,
            seed=7,
            device="cpu",
        )
        before = [w.clone() for w in m.q_net.parameters()]
        m.learn(32)
        self.assertTrue(
            any(not torch.equal(a, b) for a, b in zip(before, m.q_net.parameters()))
        )

    def test_no_double_service(self):
        self.assertEqual(transition((1, 0), [0, 0], np.zeros(2, int))[-1], 1)
        q = np.zeros((2, 5, 5, 2))
        episode(q, 2, 0.1)
        self.assertTrue(np.any(q))

    def test_policy_updates_and_split(self):
        train, test = split()
        self.assertFalse(
            {tuple(sorted(x)) for x in train.tolist()}
            & {tuple(sorted(x)) for x in test.tolist()}
        )
        base = Tiny()
        for mode in ["GRPO", "PPO"]:
            m = optimize(base, mode, train, 2, 0.001)
            self.assertTrue(torch.isfinite(m(test)).all())
            self.assertFalse(torch.equal(m(test), base(test)))
