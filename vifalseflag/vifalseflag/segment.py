"""Sentence splitting and segment grouping for Vietnamese text."""
import re

_SENT = re.compile(r"(?<=[.!?…])\s+(?=[\"“(\[]?[A-ZÀ-Ỹ0-9Đ])")


def split_sentences(text: str) -> list[str]:
    parts = []
    for para in re.split(r"\n\s*\n|\n", text):
        para = para.strip()
        if not para:
            continue
        parts.extend(s.strip() for s in _SENT.split(para) if s.strip())
    return parts


def segments(text: str, max_words: int = 120) -> list[str]:
    """Group consecutive sentences into segments of at most ``max_words`` words.

    A single sentence longer than ``max_words`` becomes its own segment.
    The AI % of a document is the share of words in segments a detector flags,
    which is how sentence/segment-based AI reports work.
    """
    out, cur, n = [], [], 0
    for s in split_sentences(text):
        w = len(s.split())
        if cur and n + w > max_words:
            out.append(" ".join(cur))
            cur, n = [], 0
        cur.append(s)
        n += w
    if cur:
        out.append(" ".join(cur))
    return out
