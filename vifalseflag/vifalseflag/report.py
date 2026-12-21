"""Write a plain-language markdown report and a chart from audit tables."""
from __future__ import annotations
import pandas as pd
from .audit import rates_over_cap, auroc

LABELS = {"H_human": "Human (pre-2022)", "P_ai_polished": "Human, AI-polished", "G_ai_generated": "Fully AI-written"}


def decide(rates: pd.DataFrame, cap: int = 30, h_max=0.02, p_max=0.10, g_min=0.50) -> pd.DataFrame:
    """Apply the pre-registered rule per detector."""
    rows = []
    for det, g in rates.groupby("detector"):
        r = {c: g.loc[g.condition == c, f"over_{cap}"].iloc[0] for c in g.condition}
        H, P, G = r.get("H_human", float("nan")), r.get("P_ai_polished", float("nan")), r.get("G_ai_generated", float("nan"))
        verdict = [f"not assessed: no {c} documents" for c, v in
                   (("H_human", H), ("P_ai_polished", P), ("G_ai_generated", G)) if v != v]
        if G < g_min:
            verdict.append("not functional (misses most fully AI-written text)")
        if H > h_max:
            verdict.append("unsafe: flags honest human text")
        if P > p_max:
            verdict.append("unsafe: flags allowed AI polishing")
        rows.append({"detector": det, "human_over_cap": H, "polished_over_cap": P, "ai_over_cap": G,
                     "verdict": "; ".join(verdict) or "within pre-registered limits"})
    return pd.DataFrame(rows)


def segment_auroc(seg: pd.DataFrame, lower_is_ai=("binoculars",)) -> pd.DataFrame:
    rows = []
    for det, g in seg.groupby("detector"):
        sign = -1 if any(det.startswith(p) for p in lower_is_ai) else 1
        H = (sign * g[g.condition == "H_human"].score).dropna().tolist()
        G = (sign * g[g.condition == "G_ai_generated"].score).dropna().tolist()
        P = (sign * g[g.condition == "P_ai_polished"].score).dropna().tolist()
        rows.append({"detector": det, "auroc_human_vs_ai": auroc(G, H), "auroc_human_vs_polished": auroc(P, H)})
    return pd.DataFrame(rows)


def chart(doc_pct: pd.DataFrame, path: str, cap: int = 30):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    dets = sorted(doc_pct.detector.unique())
    conds = [c for c in LABELS if c in set(doc_pct.condition)]
    colors = {"H_human": "#2a9d8f", "P_ai_polished": "#e9c46a", "G_ai_generated": "#e76f51"}
    fig, ax = plt.subplots(figsize=(9, 0.6 * len(dets) + 1.8))
    w = 0.8 / len(conds)
    for j, c in enumerate(conds):
        vals = [100 * (doc_pct[(doc_pct.detector == d) & (doc_pct.condition == c)].ai_percent > cap).mean() for d in dets]
        ax.barh([i + j * w for i in range(len(dets))], vals, height=w, color=colors[c], label=LABELS[c])
    ax.set_yticks([i + w for i in range(len(dets))])
    ax.set_yticklabels(dets)
    ax.invert_yaxis()
    ax.set_xlabel(f"% of documents with AI score above {cap}%")
    ax.set_xlim(0, 100)
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=3, frameon=False)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(path, dpi=160)


def safe_cap(doc_pct: pd.DataFrame, max_false_flags: int = 1) -> pd.DataFrame:
    """Lowest cap at which at most ``max_false_flags`` human documents are flagged,
    and what that cap still catches. Exploratory: with a small test set the true
    false-flag rate at this cap can still be several percent."""
    import numpy as np
    rows = []
    for det, g in doc_pct.groupby("detector"):
        H = np.sort(g[g.condition == "H_human"].ai_percent.values)
        if len(H) <= max_false_flags:
            continue
        cap = float(H[-(max_false_flags + 1)])
        P = g[g.condition == "P_ai_polished"].ai_percent
        G = g[g.condition == "G_ai_generated"].ai_percent
        rows.append({"detector": det, "cap_needed": cap,
                     "polished_flagged_at_cap": float((P > cap).mean()) if len(P) else float("nan"),
                     "ai_caught_at_cap": float((G > cap).mean()) if len(G) else float("nan")})
    return pd.DataFrame(rows)
