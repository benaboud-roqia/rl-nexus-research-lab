# What does a verifiable reward teach a small model?

Given two distinct digits, predict the larger digit. Exact match earns one. All other answers earn zero. The experiment tests a single output token. It cannot establish general reasoning ability.

## Run

```bash
python reasoning/train.py
python -m pip install transformers==4.57.3
python reasoning/train.py --model distilgpt2 --seed 7
python reasoning/train.py --model distilgpt2 --seed 42
python reasoning/train.py --model distilgpt2 --seed 91
```

Only the first command is needed for the local Transformer. The optional [DistilGPT-2](https://huggingface.co/distilgpt2) run downloads pretrained weights on first use. It caches prompt features from a frozen backbone and updates ten digit output rows. This restricted output space excludes free-form text. The tiny causal Transformer trains all its parameters on digit pairs followed by a query token.

## Protocol

The 90 ordered examples are split into 72 training and 18 test pairs. Both orientations of a pair stay together. Pairs whose sum is divisible by five are held out. Only training labels enter optimization.

1. Warm up with 30 supervised updates.
2. Continue from identical copies using supervised cross-entropy, GRPO or PPO. Each gets 600 policy optimizer steps. Sample counts and compute differ.
3. For RL, sample eight answers per prompt for 32 prompts per round. GRPO normalizes rewards within each group. One-step PPO subtracts a learned state value. Both use three passes per batch, a clipped ratio in [0.8, 1.2] and an exact categorical KL penalty of 0.02 relative to the warm-up policy.
4. Compare greedy accuracy on the held-out pairs. The supervised control has direct access to training answers throughout.

## Interpretation

In [three trials](../results/), all three continuation methods averaged 88.9% on the tiny model. DistilGPT-2 with its frozen backbone averaged 22.2% after RL versus 50% after warm-up. This negative result concerns this training setup. The tiny test set, fixed split, constrained digit head and different input encodings limit comparisons. A follow-up could repeat across multiple grouped splits and track answer entropy to investigate collapse.
