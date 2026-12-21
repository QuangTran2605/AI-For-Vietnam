import pandas as pd
from vifalseflag.segment import segments, split_sentences
from vifalseflag.audit import wilson, rates_over_cap, auroc
from vifalseflag.run import doc_ai_percent


def test_split_and_segments():
    t = "Câu thứ nhất. Câu thứ hai! Đây là câu ba?\nĐoạn mới bắt đầu."
    assert len(split_sentences(t)) == 4
    long = " ".join(["Một câu có năm từ."] * 60)
    segs = segments(long, max_words=120)
    assert all(len(s.split()) <= 120 for s in segs) and len(segs) >= 2


def test_wilson_bounds():
    lo, hi = wilson(0, 57)
    assert lo == 0 and 0.05 < hi < 0.08
    lo, hi = wilson(7, 57)
    assert lo < 7 / 57 < hi


def test_doc_ai_percent_word_weighted():
    seg = pd.DataFrame({"doc_id": ["a"] * 2, "condition": ["H_human"] * 2, "detector": ["d"] * 2,
                        "seg": [0, 1], "words": [30, 70], "score": [0.9, 0.1], "flag": [True, False]})
    pct = doc_ai_percent(seg)
    assert abs(pct.ai_percent.iloc[0] - 30.0) < 1e-9
    r = rates_over_cap(pct, caps=(20, 30))
    assert r.over_20.iloc[0] == 1.0 and r.over_30.iloc[0] == 0.0


def test_auroc():
    assert auroc([1, 2, 3], [0, 0]) == 1.0
    assert auroc([0], [0]) == 0.5
