"""Offline defensive evaluation for compatible preprocessed tables.

Expected CSV columns after preprocessing:
- score: float in [0, 1]
- activity: 0 or 1
- event: 0 or 1  (hidden from a deployed policy; used only for offline scoring)

This loader does not download CICIoMT2024. Users may import a table they prepared
from that dataset. Default laboratory traffic remains the synthetic simulator.
"""

from __future__ import annotations

import io

import numpy as np
import pandas as pd
from sklearn.metrics import (
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
    roc_curve,
)

THRESHOLDS = [0.25, 0.4, 0.55, 0.7, 0.85]


def evaluate_table(raw: bytes, threshold: float = 0.55) -> dict:
    df = pd.read_csv(io.BytesIO(raw))
    cols = {c.lower(): c for c in df.columns}
    required = ["score", "activity", "event"]
    missing = [c for c in required if c not in cols]
    if missing:
        raise ValueError(
            "Compatible tables need columns score, activity, event. Missing: "
            + ", ".join(missing)
        )
    score = df[cols["score"]].astype(float).clip(0, 1).to_numpy()
    event = df[cols["event"]].astype(int).to_numpy()
    pred = (score >= threshold).astype(int)
    tn, fp, fn, tp = confusion_matrix(event, pred, labels=[0, 1]).ravel()
    payload = {
        "n": int(len(df)),
        "threshold": threshold,
        "precision": float(precision_score(event, pred, zero_division=0)),
        "recall": float(recall_score(event, pred, zero_division=0)),
        "f1": float(f1_score(event, pred, zero_division=0)),
        "confusion": {"tn": int(tn), "fp": int(fp), "fn": int(fn), "tp": int(tp)},
        "false_positives": int(fp),
        "false_negatives": int(fn),
        "source": "imported-preprocessed-table",
        "note": "Offline defensive evaluation. Labels are used only for scoring.",
    }
    if len(np.unique(event)) == 2:
        payload["roc_auc"] = float(roc_auc_score(event, score))
        fpr, tpr, thr = roc_curve(event, score)
        payload["roc"] = {
            "fpr": fpr.round(5).tolist(),
            "tpr": tpr.round(5).tolist(),
            "thresholds": [None if np.isinf(x) else float(x) for x in thr],
        }
    return payload
