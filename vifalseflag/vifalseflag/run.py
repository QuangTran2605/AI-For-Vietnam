"""Score documents with detectors at segment level; write a long table."""
from __future__ import annotations
import pandas as pd
from .segment import segments


def score_docs(docs: pd.DataFrame, detectors, max_words: int = 120, text_col: str = "text",
               id_cols=("doc_id", "condition")) -> pd.DataFrame:
    """Return one row per (doc, segment, detector) with score, words and flag."""
    seg_rows = []
    for r in docs.itertuples(index=False):
        rd = r._asdict()
        for k, s in enumerate(segments(rd[text_col], max_words)):
            seg_rows.append({**{c: rd[c] for c in id_cols}, "seg": k, "words": len(s.split()), "seg_text": s})
    segs = pd.DataFrame(seg_rows)
    out = []
    for d in detectors:
        sc = d.score_segments(segs.seg_text.tolist())
        fl = d.flags(sc)
        t = segs.drop(columns="seg_text").copy()
        t["detector"], t["score"], t["flag"] = d.name, sc, fl
        out.append(t)
    return pd.concat(out, ignore_index=True)


def doc_ai_percent(seg_scores: pd.DataFrame, id_cols=("doc_id", "condition")) -> pd.DataFrame:
    """AI % of a document = share of its words in flagged segments (0-100)."""
    g = seg_scores.assign(fw=seg_scores.words * seg_scores.flag.astype(int))
    agg = g.groupby(list(id_cols) + ["detector"]).agg(words=("words", "sum"), fw=("fw", "sum")).reset_index()
    agg["ai_percent"] = 100.0 * agg.fw / agg.words
    return agg.drop(columns="fw")
