# Activity-aware IoMT alert thresholds

Run `python control.py iomt` from the repository root. Compare DQN and PPO with a fixed 0.55 threshold.

A simulated device switches activity with probability 0.09. An event occurs with probability 0.15. Its score is a clipped Gaussian with mean 0.16 + 0.29 × activity + 0.43 × event and standard deviation 0.12. The agent observes the current score, activity and previous threshold. The event label is hidden from the policy.

Choose one of 0.25, 0.40, 0.55, 0.70 or 0.85. An alert fires at or above the threshold. The reward subtracts four per missed event, one per false alarm and 0.1 times the absolute threshold change. Inspect both error counts and event totals in [results](../results/).

This is a defensive simulation with immediate label feedback. No CICIoMT2024 traffic is included. A useful follow-up would withhold labels for several ticks and evaluate on an unseen device group.
