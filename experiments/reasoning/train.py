"""One-token verifiable reward experiment. Optional pretrained causal LM."""

import argparse, copy, json
from pathlib import Path
import torch
from torch import nn
from torch.distributions import Categorical


class Tiny(nn.Module):
    def __init__(self):
        super().__init__()
        self.embed = nn.Embedding(11, 32)
        self.position = nn.Parameter(torch.randn(3, 32) * 0.1)
        self.block = nn.TransformerEncoderLayer(
            32, 4, 64, dropout=0.0, batch_first=True
        )
        self.head = nn.Linear(32, 10)

    def forward(self, x):
        tokens = torch.cat([x, torch.full_like(x[:, :1], 10)], 1)
        mask = torch.ones(3, 3, dtype=torch.bool).triu(1)
        return self.head(
            self.block(self.embed(tokens) + self.position, src_mask=mask)[:, -1]
        )


class Pretrained(nn.Module):
    """Cache frozen GPT-2 features. Adapt only ten output rows."""

    def __init__(self, name):
        super().__init__()
        from transformers import AutoModelForCausalLM, AutoTokenizer

        tok = AutoTokenizer.from_pretrained(name)
        lm = AutoModelForCausalLM.from_pretrained(name).eval()
        prompts = [
            f"Which number is larger, {a} or {b}? Answer:"
            for a in range(10)
            for b in range(10)
        ]
        ids = [tok.encode(" " + str(i), add_special_tokens=False) for i in range(10)]
        if not all(len(t) == 1 for t in ids):
            raise ValueError("Use a tokenizer with single digit tokens")
        tok.pad_token = tok.eos_token
        features = []
        with torch.no_grad():
            for batch in range(0, 100, 10):
                inputs = tok(
                    prompts[batch : batch + 10], padding=True, return_tensors="pt"
                )
                h = lm.base_model(**inputs).last_hidden_state
                features.append(h[torch.arange(10), inputs.attention_mask.sum(1) - 1])
        self.register_buffer("features", torch.cat(features))
        self.head = nn.Linear(h.shape[-1], 10, bias=False)
        self.head.weight.data.copy_(
            lm.get_output_embeddings().weight[[t[0] for t in ids]]
        )

    def forward(self, x):
        return self.head(self.features[10 * x[:, 0] + x[:, 1]])


def split():
    pairs = torch.tensor([(i, j) for i in range(10) for j in range(10) if i != j])
    held = pairs.sum(1) % 5 == 0
    return pairs[~held], pairs[held]


@torch.no_grad()
def accuracy(model, x):
    return round((model(x).argmax(1) == x.max(1).values).float().mean().item(), 5)


def optimize(base, mode, train, steps, lr):
    policy = copy.deepcopy(base)
    critic = nn.Sequential(nn.Linear(20, 32), nn.Tanh(), nn.Linear(32, 1))
    opt = torch.optim.Adam(policy.parameters(), lr=lr)
    fit = torch.optim.Adam(critic.parameters(), lr=0.01)
    for _ in range(steps):
        x = train[torch.randint(len(train), (32,))]
        features = nn.functional.one_hot(x, 10).float().flatten(1)
        with torch.no_grad():
            old = Categorical(logits=policy(x))
            reference = Categorical(logits=base(x))
            action = old.sample((8,))
            reward = (action == x.max(1).values).float()
            if mode == "GRPO":
                advantage = (reward - reward.mean(0)) / (
                    reward.std(0, unbiased=False) + 1e-6
                )
            else:
                advantage = reward - critic(features).flatten()
        for epoch in range(3):
            current = Categorical(logits=policy(x))
            ratio = (current.log_prob(action) - old.log_prob(action)).exp()
            surrogate = torch.minimum(
                ratio * advantage, ratio.clamp(0.8, 1.2) * advantage
            )
            kl = torch.distributions.kl_divergence(current, reference).mean()
            loss = -surrogate.mean() + 0.02 * kl
            opt.zero_grad()
            loss.backward()
            nn.utils.clip_grad_norm_(policy.parameters(), 1.0)
            opt.step()
            if mode == "PPO":
                value_loss = (
                    (critic(features).flatten() - reward.mean(0)).square().mean()
                )
                fit.zero_grad()
                value_loss.backward()
                fit.step()
    return policy


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--seed", type=int, default=7)
    p.add_argument("--steps", type=int, default=200)
    p.add_argument("--model", default="tiny")
    a = p.parse_args()
    torch.set_num_threads(1)
    torch.manual_seed(a.seed)
    train, test = split()
    base = Tiny() if a.model == "tiny" else Pretrained(a.model)
    lr = 0.001 if a.model == "tiny" else 0.0001
    warm = torch.optim.Adam(base.parameters(), lr=lr)
    for _ in range(30):
        loss = nn.functional.cross_entropy(base(train), train.max(1).values)
        warm.zero_grad()
        loss.backward()
        warm.step()
    out = Path("runs") / ("reasoning-" + a.model.replace("/", "-") + "-" + str(a.seed))
    out.mkdir(parents=True, exist_ok=True)
    scores = {}
    for mode in ["warmup", "continued_SFT", "GRPO", "PPO"]:
        torch.manual_seed(a.seed)
        model = copy.deepcopy(base)
        tune_lr = lr if a.model == "tiny" else lr / 10
        if mode == "continued_SFT":
            opt = torch.optim.Adam(model.parameters(), lr=tune_lr)
            for _ in range(a.steps * 3):
                x = train[torch.randint(len(train), (32,))]
                loss = nn.functional.cross_entropy(model(x), x.max(1).values)
                opt.zero_grad()
                loss.backward()
                opt.step()
        elif mode != "warmup":
            model = optimize(base, mode, train, a.steps, tune_lr)
        scores[mode] = dict(
            train_accuracy=accuracy(model, train), test_accuracy=accuracy(model, test)
        )
        torch.save(model.state_dict(), out / (mode + ".pt"))
    report = json.dumps(dict(config=vars(a), scores=scores), indent=2)
    print(report)
    (out / "metrics.json").write_text(report)


if __name__ == "__main__":
    main()
