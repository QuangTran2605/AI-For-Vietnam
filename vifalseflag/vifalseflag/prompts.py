"""The fixed prompts used to make the AI variants (Vietnamese)."""
POLISH = ("Hãy biên tập đoạn văn học thuật sau: sửa lỗi chính tả, ngữ pháp, dấu câu và diễn đạt cho trôi chảy, "
          "mạch lạc, đúng văn phong học thuật. Giữ nguyên nội dung, ý chính, thuật ngữ, số liệu, trích dẫn, thứ tự ý "
          "và độ dài gần như cũ. Chỉ trả về văn bản đã biên tập.\n\n{text}")
GENERATE = ("Viết một đoạn văn học thuật bằng tiếng Việt khoảng {words} từ, theo văn phong luận văn hoặc bài báo khoa học, "
            "về cùng chủ đề với đoạn mở đầu sau: «{first_sentence}». Không chép lại câu mở đầu. Chỉ trả về văn bản, "
            "chia đoạn như một chương luận văn.")


def make_variants(docs, complete, model_name: str):
    """docs: DataFrame doc_id,text. complete: callable(prompt)->str (any LLM).

    Returns DataFrame doc_id,condition,text,model for P (polished) and G (generated).
    """
    import pandas as pd
    from .segment import split_sentences
    rows = []
    for r in docs.itertuples():
        first = (split_sentences(r.text) or [r.text])[0]
        rows.append({"doc_id": r.doc_id, "condition": "P_ai_polished", "model": model_name,
                     "text": complete(POLISH.format(text=r.text))})
        rows.append({"doc_id": r.doc_id, "condition": "G_ai_generated", "model": model_name,
                     "text": complete(GENERATE.format(words=len(r.text.split()), first_sentence=first))})
    return pd.DataFrame(rows)


def openai_compatible(base_url: str, api_key: str, model: str):
    """Return a ``complete`` function for any OpenAI-compatible chat endpoint."""
    import json
    import urllib.request

    def complete(prompt: str) -> str:
        body = json.dumps({"model": model, "messages": [{"role": "user", "content": prompt}], "temperature": 0.7}).encode()
        req = urllib.request.Request(base_url.rstrip("/") + "/chat/completions", data=body,
                                     headers={"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"})
        with urllib.request.urlopen(req, timeout=300) as resp:
            return json.load(resp)["choices"][0]["message"]["content"].strip()
    return complete
