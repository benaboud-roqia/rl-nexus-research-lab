# Benchmark results

Mean ± sample standard deviation over training seeds 7, 42 and 91. Higher return is better within a task. All values are simulated or generated.

## reasoning-tiny

| Method | train_accuracy | test_accuracy |
|---|---:|---:|
| warmup | 0.699 ± 0.092 | 0.611 ± 0.147 |
| continued_SFT | 1.000 ± 0.000 | 0.889 ± 0.000 |
| GRPO | 1.000 ± 0.000 | 0.889 ± 0.111 |
| PPO | 1.000 ± 0.000 | 0.889 ± 0.111 |

## reasoning-distilgpt2

| Method | train_accuracy | test_accuracy |
|---|---:|---:|
| warmup | 0.500 ± 0.000 | 0.500 ± 0.000 |
| continued_SFT | 0.421 ± 0.016 | 0.463 ± 0.032 |
| GRPO | 0.194 ± 0.000 | 0.222 ± 0.000 |
| PPO | 0.194 ± 0.000 | 0.222 ± 0.000 |

## iomt

| Method | return | misses | false_alarms | events |
|---|---:|---:|---:|---:|
| fixed | -13.500 ± 0.000 | 1.938 ± 0.000 | 5.750 ± 0.000 | 10.125 ± 0.000 |
| DQN | -5.435 ± 0.609 | 0.958 ± 0.144 | 0.938 ± 0.108 | 10.125 ± 0.000 |
| PPO | -12.313 ± 4.048 | 1.542 ± 1.087 | 5.958 ± 0.308 | 10.125 ± 0.000 |

## glove

| Method | return | error | cost | samples |
|---|---:|---:|---:|---:|
| fixed | -5.302 ± 0.000 | 3.062 ± 0.000 | 2.240 ± 0.000 | 64.000 ± 0.000 |
| DQN | -5.169 ± 0.082 | 3.291 ± 0.283 | 1.878 ± 0.365 | 53.646 ± 10.424 |
| DoubleDQN | -5.237 ± 0.061 | 3.215 ± 0.163 | 2.021 ± 0.223 | 56.708 ± 6.570 |

## agents

| Method | return | lost | served |
|---|---:|---:|---:|
| fixed | 58.563 ± 0.000 | 6.740 ± 0.000 | 94.100 ± 0.000 |
| IQL | 85.907 ± 2.849 | 0.290 ± 0.171 | 101.810 ± 0.467 |

## energy

| Method | return | energy | dropped | sent |
|---|---:|---:|---:|---:|
| fixed | 20.016 ± 0.000 | 16.000 ± 0.000 | 0.000 ± 0.000 | 31.744 ± 0.000 |
| SAC | 21.122 ± 0.140 | 13.403 ± 1.304 | 0.000 ± 0.000 | 31.768 ± 0.095 |
| PPO | 19.574 ± 0.920 | 13.089 ± 0.475 | 0.000 ± 0.000 | 31.555 ± 0.111 |

