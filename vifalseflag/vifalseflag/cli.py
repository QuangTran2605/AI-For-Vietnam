"""Command line: vifalseflag score | report | calc | rebuild-corpus | export-docs."""
from __future__ import annotations
import argparse
import json
import os
import sys


def _read(path):
    import pandas as pd
    if path.endswith(".parquet"):
        return pd.read_parquet(path)
    if path.endswith(".jsonl"):
        return pd.read_json(path, lines=True)
    return pd.read_csv(path)


def cmd_score(a):
    from .detectors import default_detectors, Binoculars
    from .run import score_docs
    docs = _read(a.docs)
    if "condition" not in docs:
        docs["condition"] = "unlabelled"
    dets = default_detectors()
    if a.binoculars_threshold is not None:
        b = Binoculars(); b.threshold = a.binoculars_threshold; dets.append(b)
    if a.only:
        dets = [d for d in dets if any(k in d.name for k in a.only.split(","))]
    score_docs(docs, dets, max_words=a.segment_words).to_parquet(a.out)
    print(f"wrote {a.out}")


def cmd_report(a):
    import pandas as pd
    from .run import doc_ai_percent
    from .audit import rates_over_cap
    from .report import decide, segment_auroc, chart, safe_cap
    if not a.seg and not a.csv_scores:
        sys.exit("report: give --seg (from 'vifalseflag score'), --csv-scores, or both")
    seg = pd.read_parquet(a.seg) if a.seg else None
    pct = doc_ai_percent(seg) if seg is not None else pd.DataFrame(columns=["doc_id", "condition", "detector", "ai_percent"])
    for path in a.csv_scores or []:
        extra = _read(path)  # doc_id,condition,ai_percent[,detector]
        extra["detector"] = extra.get("detector", os.path.splitext(os.path.basename(path))[0])
        blank = int(extra.ai_percent.isna().sum())
        if blank:
            print(f"{path}: skipped {blank} row(s) with no ai_percent yet")
            extra = extra.dropna(subset=["ai_percent"])
        pct = pd.concat([pct, extra[["doc_id", "condition", "detector", "ai_percent"]]], ignore_index=True)
    os.makedirs(a.out_dir, exist_ok=True)
    caps = tuple(int(c) for c in a.caps.split(","))
    rates = rates_over_cap(pct, caps)
    pct.to_csv(f"{a.out_dir}/doc_ai_percent.csv", index=False)
    rates.to_csv(f"{a.out_dir}/rates_over_cap.csv", index=False)
    if {"H_human", "G_ai_generated"} <= set(pct.condition):
        decide(rates, cap=a.cap).to_csv(f"{a.out_dir}/verdicts.csv", index=False)
        if seg is not None:
            segment_auroc(seg).to_csv(f"{a.out_dir}/segment_auroc.csv", index=False)
        safe_cap(pct).to_csv(f"{a.out_dir}/safe_cap.csv", index=False)
    chart(pct, f"{a.out_dir}/over_cap.png", cap=a.cap)
    print(rates.to_string(index=False))


def cmd_calc(a):
    from .audit import wilson, expected_false_flags
    if a.students < 0 or a.tested <= 0 or not 0 <= a.flagged <= a.tested:
        sys.exit("calc: need --tested > 0, 0 <= --flagged <= --tested and --students >= 0")
    lo, hi = wilson(a.flagged, a.tested)
    rate = a.flagged / a.tested
    res = expected_false_flags(a.students, rate, lo, hi)
    print(json.dumps({"false_flag_rate": rate, "ci95": [lo, hi], "students": a.students, **res}, indent=1))
    print(f"\nOf {a.students:,} honest documents, about {res['expected']:,} would be flagged "
          f"(plausible range {res['low']:,}-{res['high']:,}).")


def cmd_rebuild(a):
    from .corpus import rebuild
    df = rebuild(a.manifest)
    df.to_parquet(a.out)
    print(f"rebuilt {len(df)} passages; hash matches: {int(df.hash_ok.sum())}/{len(df)}")


def cmd_export(a):
    from .export import export_docs
    sheet = export_docs(_read(a.docs), a.out_dir, a.format)
    print(f"wrote {len(sheet)} files and score_sheet.csv to {a.out_dir}")


def main(argv=None):
    p = argparse.ArgumentParser(prog="vifalseflag", description="Audit AI-% detectors on Vietnamese text.")
    sp = p.add_subparsers(required=True)
    s = sp.add_parser("score", help="score documents (doc_id,condition,text) with detectors")
    s.add_argument("--docs", required=True); s.add_argument("--out", default="segments.parquet")
    s.add_argument("--segment-words", type=int, default=120)
    s.add_argument("--binoculars-threshold", type=float, default=None)
    s.add_argument("--only", default=None, help="comma-separated detector name filters")
    s.set_defaults(f=cmd_score)
    r = sp.add_parser("report", help="rates over cap, verdicts, chart")
    r.add_argument("--seg", default=None, help="segment scores from 'score' (optional with --csv-scores)"); r.add_argument("--out-dir", default="results")
    r.add_argument("--cap", type=int, default=30); r.add_argument("--caps", default="20,30,50")
    r.add_argument("--csv-scores", nargs="*", help="extra tools: CSV doc_id,condition,ai_percent")
    r.set_defaults(f=cmd_report)
    c = sp.add_parser("calc", help="expected wrongly flagged students for a cohort")
    c.add_argument("--students", type=int, required=True)
    c.add_argument("--flagged", type=int, required=True, help="honest test docs over the cap")
    c.add_argument("--tested", type=int, required=True, help="honest test docs checked")
    c.set_defaults(f=cmd_calc)
    b = sp.add_parser("rebuild-corpus", help="rebuild the human test set from FineWeb-2")
    b.add_argument("--manifest", default="data/manifest.csv"); b.add_argument("--out", default="human.parquet")
    b.set_defaults(f=cmd_rebuild)
    e = sp.add_parser("export-docs", help="write documents as files to score by hand, plus a score sheet")
    e.add_argument("--docs", required=True, help="doc_id,condition,text (csv, jsonl or parquet)")
    e.add_argument("--out-dir", default="to_score"); e.add_argument("--format", choices=["docx", "txt"], default="docx")
    e.set_defaults(f=cmd_export)
    a = p.parse_args(argv)
    a.f(a)


if __name__ == "__main__":
    main()
