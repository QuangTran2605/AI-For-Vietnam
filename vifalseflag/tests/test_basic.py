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


def test_calc_rejects_bad_counts():
    import pytest
    from vifalseflag.cli import main
    for args in (["--tested", "0", "--flagged", "0"], ["--tested", "5", "--flagged", "6"]):
        with pytest.raises(SystemExit):
            main(["calc", "--students", "100", *args])


def test_calibrate_flags_at_most_fpr():
    from vifalseflag.detectors import Binoculars
    xs = [i / 120 for i in range(120)]
    t = Binoculars.calibrate(xs, fpr=0.01)
    assert sum(x < t for x in xs) == 1          # 1 of 120 <= 1%
    assert Binoculars.calibrate([0.5, 0.6], fpr=0.01) == 0.5   # too few to flag any


def test_decide_reports_missing_condition():
    from vifalseflag.report import decide
    pct = pd.DataFrame({"doc_id": ["a", "b"], "condition": ["H_human", "G_ai_generated"],
                        "detector": ["d", "d"], "ai_percent": [0.0, 90.0]})
    v = decide(rates_over_cap(pct)).verdict.iloc[0]
    assert "P_ai_polished" in v and "within" not in v


def test_report_from_csv_scores_only(tmp_path):
    from vifalseflag.cli import main
    rows = [(f"d{i}", c, v) for i in range(4) for c, v in
            (("H_human", 10.0 * i), ("P_ai_polished", 40.0), ("G_ai_generated", 90.0))]
    src = tmp_path / "my_tool.csv"
    pd.DataFrame(rows, columns=["doc_id", "condition", "ai_percent"]).to_csv(src, index=False)
    main(["report", "--out-dir", str(tmp_path / "out"), "--csv-scores", str(src)])
    v = pd.read_csv(tmp_path / "out" / "verdicts.csv")
    assert v.detector.iloc[0] == "my_tool" and v.human_over_cap.iloc[0] == 0.0
    assert "allowed AI polishing" in v.verdict.iloc[0]


def test_export_docs_and_partial_sheet(tmp_path):
    import zipfile
    from vifalseflag.cli import main
    rows = [(f"d{i}", c, f"Đoạn văn <{i}> & thử nghiệm.\nDòng hai.") for i in range(3)
            for c in ("H_human", "P_ai_polished", "G_ai_generated")]
    src = tmp_path / "docs.csv"
    pd.DataFrame(rows, columns=["doc_id", "condition", "text"]).to_csv(src, index=False)
    out = tmp_path / "to_score"
    main(["export-docs", "--docs", str(src), "--out-dir", str(out)])
    sheet = pd.read_csv(out / "score_sheet.csv")
    assert len(sheet) == 9 and sheet.ai_percent.isna().all() and (out / "d0_H.docx").exists()
    xml = zipfile.ZipFile(out / "d0_H.docx").read("word/document.xml").decode("utf-8")
    assert "Đoạn văn &lt;0&gt; &amp; thử nghiệm." in xml and xml.count("<w:p>") == 2
    # a half-filled sheet still gives a report on the rows that have scores
    sheet.loc[sheet.condition == "H_human", "ai_percent"] = [0, 10, 50]
    filled = tmp_path / "kiemtratailieu.csv"
    sheet.to_csv(filled, index=False)
    main(["report", "--out-dir", str(tmp_path / "rep"), "--csv-scores", str(filled)])
    r = pd.read_csv(tmp_path / "rep" / "rates_over_cap.csv")
    assert list(r.condition) == ["H_human"] and r.n.iloc[0] == 3 and r.over_30_k.iloc[0] == 1
