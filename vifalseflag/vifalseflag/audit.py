"""Turn document AI % scores into the numbers a rule-writer needs."""
from __future__ import annotations
import math
import pandas as pd


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


def rates_over_cap(doc_pct: pd.DataFrame, caps=(20, 30, 50)) -> pd.DataFrame:
    """Share of documents whose AI % is above each cap, with 95% Wilson CIs."""
    rows = []
    for (det, cond), g in doc_pct.groupby(["detector", "condition"]):
        n = len(g)
        row = {"detector": det, "condition": cond, "n": n, "mean_ai_percent": g.ai_percent.mean()}
        for cap in caps:
            k = int((g.ai_percent > cap).sum())
            lo, hi = wilson(k, n)
            row[f"over_{cap}"] = k / n
            row[f"over_{cap}_ci"] = f"{100*lo:.0f}-{100*hi:.0f}%"
            row[f"over_{cap}_k"] = k
        rows.append(row)
    return pd.DataFrame(rows)


def auroc(pos: list[float], neg: list[float]) -> float:
    """P(score_pos > score_neg) with ties counted half."""
    if not pos or not neg:
        return float("nan")
    s = 0.0
    for p in pos:
        for q in neg:
            s += 1.0 if p > q else 0.5 if p == q else 0.0
    return s / (len(pos) * len(neg))


def expected_false_flags(n_students: int, rate: float, lo: float, hi: float) -> dict:
    """How many honest documents a cap would flag in a cohort of ``n_students``."""
    return {"expected": round(n_students * rate), "low": round(n_students * lo), "high": round(n_students * hi)}
