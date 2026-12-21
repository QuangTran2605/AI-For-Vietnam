# ViFalseFlag: máy dò AI nghi oan bao nhiêu bài viết tiếng Việt? / How often do AI detectors wrongly flag Vietnamese academic writing?

Part of [AI-For-Vietnam](../README.md) · **Tiếng Việt** · [English below](#english)

ViFalseFlag là **bộ chuẩn (benchmark) và bộ công cụ kiểm định** cho các công cụ đo "tỉ lệ AI" trên văn bản học thuật tiếng Việt. Nó trả lời đúng câu hỏi mà quy chế cần: **nếu đặt trần "tỉ lệ AI" X%, bao nhiêu bài do người viết sẽ bị nghi oan?**

Trước ngày 30/6/2027, các trường đại học phải ban hành quy định sử dụng AI (Công văn 9164/BGDĐT-GDĐH). Một số dự thảo đã đặt trần 30%, đo bằng "phần mềm kiểm tra".

> **Tình trạng: dừng ở bản v0.1 (12/2026).** Bản thí điểm này hiện không được phát triển tiếp. Nó chỉ thử các công cụ mở, miễn phí. Một lượt tìm kiếm (không đầy đủ) các quy định của trường đại học vào tháng 12/2026 cho thấy công cụ được nêu tên nhiều nhất là Turnitin, mà phần phát hiện AI của Turnitin không hỗ trợ tiếng Việt (không tạo báo cáo), và sản phẩm trong nước duy nhất tìm thấy có báo "tỉ lệ AI" là KiemTraTaiLieu.vn. Cả hai chưa được thử ở đây. Ai có tài khoản KiemTraTaiLieu.vn có thể thử theo mục "Scoring a commercial tool by hand" bên dưới; đó là bước tiếp theo có ích nhất.

### Kết quả v0.1 (thí điểm, 12/2026)

6 công cụ phát hiện AI miễn phí hỗ trợ tiếng Việt, thử trên 57 đoạn luận văn, báo cáo và bài báo **viết trước khi có ChatGPT** (lưu trữ web 2014–2021):

- Công cụ tốt nhất vẫn chấm **7/57 bài do người viết (12%) là "trên 30% AI"**. Với 5.000 bài nộp dài cỡ này (khoảng 500 từ) mỗi năm, đó là khoảng **600 người viết trung thực bị nghi oan**.
- Khi chỉ nhờ AI **sửa chính tả và câu chữ** (việc nhiều quy định cho phép), tỉ lệ bị gắn cờ tăng lên **42%**.
- Ba trong sáu công cụ gắn cờ **gần như mọi bài** do người viết.
- Không công cụ nào đạt ngưỡng an toàn đặt trước (≤ 2% bài do người viết, ≤ 10% bài được AI biên tập).

Chi tiết: [RESULTS.md](RESULTS.md) · Kế hoạch đăng ký trước: [PREREGISTRATION.md](PREREGISTRATION.md)

![Tỉ lệ bài vượt trần 30%](results/over_cap.png)

### Bảng xếp hạng v0.1

Chỉ số chính: **tỉ lệ nghi oan ở trần 30%** trên bài do người viết (càng thấp càng tốt), kèm tỉ lệ bắt được bài do AI viết. Đạt chuẩn khi nghi oan ≤ 2% (người viết) và ≤ 10% (AI biên tập), đồng thời bắt được ≥ 50% bài AI viết.

| Công cụ | Nghi oan: người viết | Nghi oan: AI biên tập | Bắt được: AI viết | Đạt? |
|---|---|---|---|---|
| phobert-large-vn | 12% | 42% | 100% | Không |
| phobert-base-vn-news | 16% | 46% | 91% | Không |
| xlmr-vn-4class | 84% | 86% | 88% | Không |
| phobert-base-vn-a | 95% | 98% | 100% | Không |
| xlmr-multilingual | 98% | 100% | 100% | Không |
| binoculars-qwen0.5b | 0% | 4% | 11% | Không (gần như không phát hiện được AI) |

Muốn thêm công cụ của bạn (kể cả công cụ thương mại)? Chạy bộ chuẩn và gửi tệp điểm `doc_id,condition,ai_percent` qua issue.

### Dùng để làm gì (và không dùng để làm gì)

ViFalseFlag **không chấm bài của sinh viên** và không thay thế công cụ phát hiện AI. Nó **kiểm tra chính công cụ đó**, dành cho người chọn công cụ và người soạn quy định:

1. **Trước khi mua hay dùng một công cụ:** chạy nó trên luận văn cũ của trường (viết trước 2022) để biết tỉ lệ nghi oan thực tế, và đưa yêu cầu như "≤ 2% trên văn bản của chúng tôi" vào hợp đồng.
2. **Khi soạn quy định theo Công văn 9164:** biết trần 30% có đứng vững không, và mỗi năm sẽ có khoảng bao nhiêu sinh viên trung thực bị gắn cờ.
3. **Khi báo cáo lên Bộ:** Công văn 9164 yêu cầu rà soát các hệ thống AI dùng trong đánh giá và báo cáo chỉ số có minh chứng; báo cáo kiểm định là minh chứng đó.
4. **Khi một sinh viên bị nghi:** hội đồng biết điểm "35% AI" của công cụ đó đáng tin đến đâu.
5. **Sau mỗi lần công cụ cập nhật:** chạy lại mỗi học kỳ.

Với các công cụ đã thử, điểm "tỉ lệ AI" chỉ nên là lý do để trao đổi với sinh viên, không bao giờ là bằng chứng.

### Bộ công cụ làm được gì

1. **Dựng lại bộ văn bản người viết** từ dữ liệu công khai FineWeb-2 (chỉ công bố mã định danh và đường dẫn, không công bố nguyên văn).
2. **Tạo bản do AI biên tập và bản do AI viết** bằng bất kỳ mô hình nào, với lời nhắc cố định.
3. **Chấm điểm** bằng các công cụ mở, hoặc **nhập điểm từ công cụ thương mại** qua tệp CSV (không tự động hoá trái điều khoản của nhà cung cấp).
4. **Báo cáo theo đúng đơn vị của quy định**: bao nhiêu % bài vượt trần 20/30/50%, kèm khoảng tin cậy, kết luận đạt/không đạt, và mức trần cần thiết để gần như không nghi oan ai.
5. **Trang kiểm định chạy ngay trên trình duyệt**, không cần cài đặt: mở [web/index.html](web/index.html), gõ hoặc dán "tỉ lệ AI" của từng bài (hoặc nạp tệp CSV) để xem tỉ lệ vượt trần, kết luận và số người bị nghi oan. Bản rút gọn chỉ tính số người: [web/calculator.html](web/calculator.html).

Nhà trường có thể chạy cùng quy trình trên văn bản của chính mình (bài nộp trước 2022) để kiểm tra công cụ định mua.

### Dùng thử

```bash
pip install -e .
vifalseflag calc --students 5000 --flagged 7 --tested 57      # bao nhiêu người bị nghi oan?
vifalseflag rebuild-corpus --manifest data/manifest.csv       # dựng lại 57 đoạn văn bản người viết
vifalseflag score --docs my_docs.csv --out segments.parquet   # my_docs.csv: doc_id,condition,text
vifalseflag report --seg segments.parquet --out-dir results --csv-scores my_tool.csv
```

Với công cụ thương mại không có API (ví dụ KiemTraTaiLieu.vn): `vifalseflag export-docs --docs docs.parquet --out-dir to_score` tạo mỗi bài một tệp .docx và một bảng `score_sheet.csv` để ghi "tỉ lệ AI" bằng tay, rồi chạy `vifalseflag report --csv-scores <tệp>.csv`.

`condition` nhận các giá trị `H_human`, `P_ai_polished`, `G_ai_generated`. Tệp CSV của công cụ khác cần các cột `doc_id,condition,ai_percent`.

### Khuyến nghị cho người soạn quy định

- Đừng dùng một con số "tỉ lệ AI" làm căn cứ kỷ luật. Nếu dùng, coi nó là tín hiệu để trao đổi, không phải bằng chứng.
- Trước khi chọn công cụ, hãy chạy thử nó trên văn bản của chính trường mình viết trước 2022 và công bố tỉ lệ nghi oan.
- Ưu tiên khai báo việc dùng AI và đánh giá quá trình (bản nháp, vấn đáp), như hướng dẫn của Bộ GD&ĐT cho phổ thông (Công văn 5588) đã gợi ý.

### Giới hạn

v0.1 là bản thí điểm 57 đoạn văn bản (mỗi đoạn khoảng 500 từ, tức khoảng 5 phân đoạn), chỉ với công cụ miễn phí; tỉ lệ vượt trần của một khoá luận dài đầy đủ có thể khác và chưa được đo. 28 trong 57 đoạn lấy từ các trang thẻ (tag) của tailieu.vn, nơi một trang liệt kê nhiều tài liệu; chưa thử Turnitin (không hỗ trợ tiếng Việt) hay phần mềm thương mại trong nước. Bản biên tập và bản viết mới do một mô hình AI tạo ra. Xem đầy đủ trong RESULTS.md.

---

<a id="english"></a>
## English

**ViFalseFlag** is a **benchmark and audit kit** for "AI %" detectors on Vietnamese academic text. It answers the question a rule actually needs: **if we cap the AI share at X%, how many honest documents get flagged?**

Vietnamese universities must publish AI-use rules by 30 June 2027. Some drafts cap the "AI share" of a submission at 30%, measured by "checking software".

> **Status: frozen at v0.1 (December 2026).** This pilot is not being developed further for now. It covers free, open detectors only. A non-exhaustive search of university rules in December 2026 found Turnitin to be the tool named most often, although its AI detection does not support Vietnamese (no report is generated), and KiemTraTaiLieu.vn to be the one domestic product found that reports an "AI %". Neither was tested here. Scoring KiemTraTaiLieu.vn with the steps under "Scoring a commercial tool by hand" is the most useful next step for anyone with an account.

### v0.1 results (pilot, December 2026)

6 free detectors that claim Vietnamese support, run on 57 thesis, report and journal passages **written before ChatGPT** (web captures from 2014–2021):

- The best detector still put **7 of 57 human passages (12%) above a 30% AI cap**. At 5,000 submissions of this length (about 500 words) a year, that is about **600 honest writers** flagged.
- Asking an AI only to **fix grammar and wording**, a use many rules allow, raised that to **42%**.
- Three of the six detectors flagged **almost every** human passage.
- No detector met the limits fixed in advance (≤ 2% of human, ≤ 10% of AI-polished documents over the cap, while catching ≥ 50% of AI-written ones).

Details in [RESULTS.md](RESULTS.md); the plan, frozen before scoring, in [PREREGISTRATION.md](PREREGISTRATION.md).

### What it is for (and what it is not)

ViFalseFlag **does not grade students' work** and is not another AI detector. It **tests the detector**, for the people who choose the tool and write the rule:

1. **Before buying or adopting a detector:** run it on the university's own pre-2022 theses, get its real false-flag rate, and write a limit such as "≤ 2% on our text" into the contract.
2. **When writing the rule required by Dispatch 9164:** see whether a 30% cap holds up and how many honest students it would flag each year.
3. **When reporting to the Ministry:** Dispatch 9164 asks universities to review the AI systems used in assessment and report evidence; the audit report is that evidence.
4. **When a student is accused:** the committee knows what a "35% AI" score from that tool is worth.
5. **After each tool update:** re-run every semester.

For the tools tested so far, an "AI %" score should only ever be a reason to talk with a student, never proof.

### Benchmark design

| Part | v0.1 |
|---|---|
| Human set (H) | 57 Vietnamese academic passages (28 of them from tailieu.vn tag pages), avg. 517 words, Common Crawl 2014–2021 via FineWeb-2; ids, URLs and SHA-256 hashes in `data/manifest.csv` |
| AI-polished (P) | each H passage polished with a fixed prompt (`vifalseflag/prompts.py`) |
| AI-written (G) | same topic and length, written from the first sentence only |
| Unit | document "AI %" = share of words in flagged 120-word segments |
| Primary metric | **false-flag rate at a 30% cap** on H, with 95% Wilson interval |
| Secondary | false-flag rate on P; share of G caught; 20% and 50% caps; the cap needed to flag ≤ 1 H document |
| Pass | H ≤ 2%, P ≤ 10%, G ≥ 50% at the 30% cap |

Leaderboard: see the table above. Submit a tool's document scores (`doc_id,condition,ai_percent`) through an issue.

### Quick start

```bash
pip install -e .
vifalseflag calc --students 5000 --flagged 7 --tested 57
vifalseflag rebuild-corpus --manifest data/manifest.csv
vifalseflag score --docs my_docs.csv --out segments.parquet
vifalseflag report --seg segments.parquet --out-dir results --csv-scores my_tool.csv
```

Runs on a laptop CPU (about 1 hour for 171 documents and 6 detectors). Python ≥ 3.10.

No install needed for scores you already have: open [web/index.html](web/index.html) in a browser, type or paste each document's "AI %" (or load a CSV), and it shows the share over the cap, the verdict and the number of honest writers flagged. `vifalseflag report --csv-scores my_tool.csv` does the same from the command line.

### Scoring a commercial tool by hand

Web checkers such as KiemTraTaiLieu.vn have no API and are not automated here. To test one:

```bash
vifalseflag export-docs --docs docs.parquet --out-dir to_score   # one .docx per document + score_sheet.csv
# upload each file to the tool, type the "AI %" it reports into score_sheet.csv, save it as <tool>.csv
vifalseflag report --out-dir results_tool --csv-scores kiemtratailieu.csv
```

`docs.parquet` holds `doc_id,condition,text` (the rebuilt human passages plus your AI-polished and AI-written variants). Record the tool's name, plan and the date you scored, since tools change. Rows left blank are skipped, so a partly filled sheet still gives a report. Delete the uploaded files from the tool afterwards: the passages are third-party text.

### Layout

```
vifalseflag/     the package (segmenting, detectors, scoring, statistics, report, CLI)
data/            manifest of the 57 human passages (ids, URLs, crawl dates, SHA-256), no text
results/         per-document AI % (no text), rates over caps, verdicts, chart
scripts/         how the corpus was found in FineWeb-2
web/             browser audit page (index.html) and the simple calculator
tests/           unit tests (pytest)
```

### Data and licence

Code: MIT (see the [repository licence](../LICENSE)). The human passages are third-party web text; we do not redistribute them. FineWeb-2 is released under ODC-By; copyright in page text stays with its authors. Results files contain scores only.

This is an independent research prototype, not an official MOET tool. Issues and results from other tools are welcome.
