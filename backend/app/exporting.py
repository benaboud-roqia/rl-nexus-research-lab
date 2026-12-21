from __future__ import annotations

import csv
import io
import json
from datetime import datetime, timezone

from .results import catalog, summarize_task


def csv_results(task: str | None = None) -> str:
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["task", "method", "metric", "mean", "std", "seed7", "seed42", "seed91"])
    tasks = [task] if task else list(catalog())
    data = catalog()
    for name in tasks:
        block = data[name]
        if not block.get("available"):
            continue
        for method, metrics in block["methods"].items():
            for metric, stats in metrics.items():
                vals = stats["values"]
                writer.writerow(
                    [name, method, metric, stats["mean"], stats["std"], *vals]
                )
    return buf.getvalue()


def latex_table(task: str) -> str:
    block = summarize_task(task)
    methods = block["methods"]
    metrics = list(next(iter(methods.values())))
    header = "Method & " + " & ".join(metrics) + r" \\"
    lines = [
        r"\begin{tabular}{l" + "r" * len(metrics) + "}",
        r"\hline",
        header,
        r"\hline",
    ]
    for method, row in methods.items():
        cells = [f"{row[m]['mean']:.3f} $\\pm$ {row[m]['std']:.3f}" for m in metrics]
        lines.append(method.replace("_", r"\_") + " & " + " & ".join(cells) + r" \\")
    lines += [r"\hline", r"\end{tabular}"]
    return "\n".join(lines)


def notebook(task: str) -> dict:
    block = summarize_task(task)
    return {
        "nbformat": 4,
        "nbformat_minor": 5,
        "metadata": {
            "kernelspec": {
                "display_name": "Python 3",
                "language": "python",
                "name": "python3",
            }
        },
        "cells": [
            {
                "cell_type": "markdown",
                "metadata": {},
                "source": [
                    f"# RL Nexus export — {task}\n",
                    "Measured reference results. Seeds 7, 42, 91.\n",
                ],
            },
            {
                "cell_type": "code",
                "metadata": {},
                "execution_count": None,
                "outputs": [],
                "source": [
                    "import json\n",
                    f"results = json.loads('''{json.dumps(block)}''')\n",
                    "results['methods']\n",
                ],
            },
        ],
    }


def pdf_report(task: str | None = None) -> bytes:
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfgen import canvas

    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    width, height = A4
    y = height - 48
    c.setFont("Times-Bold", 16)
    c.drawString(48, y, "RL Nexus — measured research report")
    y -= 22
    c.setFont("Times-Roman", 11)
    c.drawString(48, y, "Author: Roqia Benaboud  |  Larbi Ben M'hidi University, Algeria")
    y -= 16
    c.drawString(48, y, datetime.now(timezone.utc).strftime("Generated %Y-%m-%d %H:%M UTC"))
    y -= 16
    c.drawString(48, y, "Values are means ± sample SD over seeds 7, 42 and 91. No fabricated metrics.")
    y -= 28
    data = catalog()
    tasks = [task] if task else list(data)
    for name in tasks:
        block = data[name]
        if y < 80:
            c.showPage()
            y = height - 48
        c.setFont("Times-Bold", 13)
        c.drawString(48, y, name)
        y -= 18
        c.setFont("Times-Roman", 10)
        if not block.get("available"):
            c.drawString(48, y, "No versioned results.")
            y -= 16
            continue
        for method, metrics in block["methods"].items():
            parts = [
                f"{k} {v['mean']:.3f}±{v['std']:.3f}" for k, v in metrics.items()
            ]
            line = f"{method}: " + "; ".join(parts)
            c.drawString(56, y, line[:110])
            y -= 14
        y -= 10
    c.save()
    return buf.getvalue()
