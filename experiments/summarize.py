"""Summarize matching runs. Keep different tasks on separate scales."""

import json, statistics
from pathlib import Path


def summarize(folder):
    lines = [
        "# Benchmark results",
        "",
        "Mean ± sample standard deviation over training seeds 7, 42 and 91. Higher return is better within a task. All values are simulated or generated.",
        "",
    ]
    tasks = ["reasoning-tiny", "iomt", "glove", "agents", "energy"]
    if all(
        (folder / f"reasoning-distilgpt2-{s}" / "metrics.json").exists()
        for s in [7, 42, 91]
    ):
        tasks.insert(1, "reasoning-distilgpt2")
    for name in tasks:
        rows = [
            json.loads((folder / f"{name}-{s}" / "metrics.json").read_text())["scores"]
            for s in [7, 42, 91]
        ]
        metrics = list(next(iter(rows[0].values())))
        lines.extend(
            [
                "## " + name,
                "",
                "| Method | " + " | ".join(metrics) + " |",
                "|---|" + "---:|" * len(metrics),
            ]
        )
        for method in rows[0]:
            cells = []
            for metric in metrics:
                values = [r[method][metric] for r in rows]
                cells.append(
                    f"{statistics.mean(values):.3f} ± {statistics.stdev(values):.3f}"
                )
            lines.append("| " + method + " | " + " | ".join(cells) + " |")
        lines.append("")
    return "\n".join(lines)


if __name__ == "__main__":
    print(summarize(Path("runs")))
