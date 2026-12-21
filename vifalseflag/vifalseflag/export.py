"""Export documents as files to score by hand in a web tool, plus a blank score sheet.

Commercial checkers have no API and their terms do not allow automated use, so
a person uploads each file and types the reported "AI %" into the sheet.
"""
from __future__ import annotations
import os
import zipfile
from xml.sax.saxutils import escape

SHORT = {"H_human": "H", "P_ai_polished": "P", "G_ai_generated": "G"}
_TYPES = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
          '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
          '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
          '<Default Extension="xml" ContentType="application/xml"/>'
          '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
          '</Types>')
_RELS = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
         '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
         '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>'
         '</Relationships>')


def write_docx(path: str, text: str) -> None:
    """Write plain paragraphs to a minimal .docx (no extra dependency)."""
    paras = "".join(f'<w:p><w:r><w:t xml:space="preserve">{escape(p)}</w:t></w:r></w:p>'
                    for p in text.split("\n") if p.strip())
    doc = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
           '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
           f'<w:body>{paras}</w:body></w:document>')
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", _TYPES)
        z.writestr("_rels/.rels", _RELS)
        z.writestr("word/document.xml", doc)


def export_docs(docs, out_dir: str, fmt: str = "docx"):
    """Write one file per document and ``score_sheet.csv`` (doc_id,condition,file,ai_percent)."""
    import pandas as pd
    os.makedirs(out_dir, exist_ok=True)
    rows = []
    for r in docs.itertuples(index=False):
        cond = getattr(r, "condition", "H_human")
        name = f"{r.doc_id}_{SHORT.get(cond, cond)}.{fmt}"
        path = os.path.join(out_dir, name)
        if fmt == "docx":
            write_docx(path, r.text)
        else:
            with open(path, "w", encoding="utf-8") as f:
                f.write(r.text)
        rows.append({"doc_id": r.doc_id, "condition": cond, "file": name, "ai_percent": ""})
    sheet = pd.DataFrame(rows).sort_values(["doc_id", "condition"])
    sheet.to_csv(os.path.join(out_dir, "score_sheet.csv"), index=False)
    return sheet
