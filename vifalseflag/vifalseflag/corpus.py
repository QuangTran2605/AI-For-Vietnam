"""Rebuild the human test set from FineWeb-2 (Common Crawl 2013-2021).

We publish only a manifest (ids, URLs, crawl dates, hashes), never the text.
Anyone can rebuild the exact passages from the public FineWeb-2 dataset
(ODC-By; copyright in the page text stays with its authors).
"""
from __future__ import annotations
import hashlib
import re

REPO = "datasets/HuggingFaceFW/fineweb-2/data/vie_Latn/train/{file}.parquet"
VN = re.compile(r"[àáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹđ]", re.I)
BAD = re.compile(r"(http|www\.|download|tải về|tải xuống|xem thêm|click|đăng nhập|đăng ký|bình luận|chia sẻ|facebook|copyright|liên hệ|hotline|zalo|\.pdf|\.doc|trang \d+|=====|\.\.\.\.\.)", re.I)
REFS = re.compile(r"(?:TÀI LIỆU THAM KHẢO|Tài liệu tham khảo|Tài Liệu Tham Khảo)")


def _prose(line: str) -> bool:
    w = line.split()
    if len(w) < 12 or BAD.search(line):
        return False
    vn = sum(1 for t in w if VN.search(t)) / len(w)
    dig = sum(c.isdigit() for c in line) / max(1, len(line))
    return vn > 0.35 and dig < 0.06 and line.rstrip()[-1:] in ".;:!?)”\""


def passage(text: str, lo: int = 280, hi: int = 650) -> tuple[str, int]:
    """Longest run of clean prose lines before the reference list, cut to <= hi words."""
    text = REFS.split(text)[0]
    best, cur = [], []
    wc = lambda xs: sum(len(x.split()) for x in xs)
    for line in (l.strip() for l in text.split("\n")):
        if _prose(line):
            cur.append(line)
        else:
            if wc(cur) > wc(best):
                best = cur
            cur = []
    if wc(cur) > wc(best):
        best = cur
    out, n = [], 0
    for line in best:
        if n + len(line.split()) > hi and n >= lo:
            break
        out.append(line)
        n += len(line.split())
    return "\n".join(out), n


def sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def rebuild(manifest_csv: str):
    """Return a DataFrame doc_id,text rebuilt from FineWeb-2, checking each hash."""
    import pandas as pd
    import pyarrow.parquet as pq
    from huggingface_hub import HfFileSystem
    fs = HfFileSystem()
    m = pd.read_csv(manifest_csv)
    rows = []
    for (file, rg), g in m.groupby(["fineweb_file", "row_group"]):
        t = pq.ParquetFile(fs.open(REPO.format(file=file))).read_row_group(int(rg), columns=["id", "text"]).to_pandas()
        t = t.set_index("id")
        for r in g.itertuples():
            p, _ = passage(t.loc[r.fineweb_id, "text"])
            rows.append({"doc_id": r.doc_id, "text": p, "hash_ok": sha(p) == r.sha256})
    return pd.DataFrame(rows)
