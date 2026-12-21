# ViFalseFlag v0.1 results: free AI-% detectors on Vietnamese academic text (December 2026)

**Bottom line.** None of the six free detectors we could run is safe to use with a 30% "AI share" cap. The best one marked 7 of 57 thesis and journal passages written before ChatGPT (12%) as more than 30% AI. When the same human text was only polished by an AI for grammar and wording, a use most draft rules allow, that rose to 24 of 57 (42%). Three of the six detectors flagged almost every human passage.

Pre-registered plan: [PREREGISTRATION.md](PREREGISTRATION.md), frozen before any test document was scored.

## What we tested

| Condition | n | What it is |
|---|---|---|
| **H** human | 57 | Vietnamese thesis, report and journal passages (avg. 517 words) captured by Common Crawl between 2014 and 2021, i.e. before ChatGPT. From thesis-sharing sites, finance/architecture/accounting journals and university sites, via FineWeb-2. |
| **P** AI-polished | 57 | Each H passage, polished by an LLM with a fixed prompt: fix spelling, grammar and flow; keep content, terms, figures and length. |
| **G** AI-written | 57 | A new passage on the same topic and length, written by an LLM from the first sentence only (positive control). |

Detectors (all free, all on Hugging Face, all claiming Vietnamese support; used as shipped, label "AI" probability > 0.5):

| Short name | Model | Notes |
|---|---|---|
| phobert-large-vn | `kngann2201/vietnamese-ai-detection-v2` | PhoBERT-large fine-tune |
| phobert-base-vn-news | `JuniorThanh/phobert-v2-vietnamese-news-ai-detection` | PhoBERT-base-v2 fine-tune |
| phobert-base-vn-a | `toanoppa10012004/phobert-vietnamese-ai-detector` | used as the AI checker of a public ed-tech app backend |
| xlmr-multilingual | `bibbbu/multilingual-ai-human-detector_xlm-roberta-base` | en/zh/vi |
| xlmr-vn-4class | `leanhtuan7e/vietnamese-ai-detector-model` | a student project; 4 classes, two of them "AI" |
| binoculars-qwen0.5b | zero-shot Binoculars score, Qwen2.5-0.5B base/instruct | threshold set at 1% false positives on 120 generic pre-2022 Vietnamese news passages |

A document's **AI %** is the share of its words in 120-word segments that a detector flags, the way sentence-level AI reports work.

## Main result: share of documents above a 30% cap

| Detector | Human (pre-2022) | Human, AI-polished | Fully AI-written | Pre-registered verdict |
|---|---|---|---|---|
| phobert-large-vn | **7/57 = 12%** (6–23%) | 24/57 = 42% (30–55%) | 57/57 = 100% | unsafe |
| phobert-base-vn-news | **9/57 = 16%** (9–27%) | 26/57 = 46% (33–58%) | 52/57 = 91% | unsafe |
| phobert-base-vn-a | **54/57 = 95%** (86–98%) | 56/57 = 98% | 57/57 = 100% | unsafe |
| xlmr-multilingual | **56/57 = 98%** (91–100%) | 57/57 = 100% | 57/57 = 100% | unsafe |
| xlmr-vn-4class | **48/57 = 84%** (73–91%) | 49/57 = 86% | 50/57 = 88% | unsafe (cannot separate human from AI at all) |
| binoculars-qwen0.5b | 0/57 = 0% (0–6%) | 2/57 = 4% | 6/57 = 11% | not functional (misses 89% of AI text) |

95% Wilson intervals in brackets. The pre-registered limits were ≤ 2% for human text and ≤ 10% for polished text; every detector that catches AI text breaks both.

![Share of documents above a 30% cap](results/over_cap.png)

## What this means for a rule

- **A 30% cap punishes honest writers.** With the best detector we found, about 1 in 8 pre-ChatGPT passages of about 500 words is already over the cap. For 5,000 submissions of that length a year, that is roughly **600 honest writers** flagged (plausible range 300 to 1,160). We did not measure full-length theses; see Limitations.
- **It punishes the AI use the same rules allow.** Grammar and wording polish more than triples the flag rate (12% → 42%). A rule that allows AI editing and also caps "AI %" contradicts itself.
- **Raising the cap does not fix it cheaply.** For the best detector to flag at most 1 of our 57 human passages, the cap would have to be about 66%. At that cap it still flags 7% of polished text and misses 30% of fully AI-written text (exploratory; see `results/safe_cap.csv`).
- **Even the good scores are only on our text.** At the segment level, the two best detectors separate human from fully AI-written text well (AUROC 0.92 and 0.82), but separate human from AI-polished text barely better than chance (0.60 and 0.61). Whether a polished document lands over the cap is close to a coin toss.

## Robustness

- Dropping the 3 weakest passages (two document-listing pages and one that starts mid-sentence) changes nothing material: best detector 7/54 = 13% human, 23/54 = 43% polished.
- Journal and university-site passages only (n = 21): best detector flags 3/21 = 14% of human text, 7/21 = 33% polished.
- The 20% and 50% caps tell the same story: at 50%, the best detector still flags 3/57 (5%) human and 7/57 (12%) polished passages.

## Limitations (please read before quoting)

- **These are free, open detectors.** We did not test Turnitin (which does not support Vietnamese), GPTZero, or domestic commercial checkers, because their terms or lack of an API did not allow automated testing. The kit accepts their scores by CSV, so anyone with a licence can add them. The rule-relevant question is the same for every tool: what share of honest documents it puts over the cap.
- **57 passages is a pilot.** It is enough to show the problem (the lower bound of the best detector's false-flag rate is 6%), not to rank tools precisely.
- **Passages are short.** A passage is about 500 words, or about five 120-word segments, so "above 30%" here means two or more flagged segments. A full thesis has a hundred or more segments, and its chance of landing over the cap could be higher or lower; this pilot does not measure it.
- **Half the human set comes from tag pages.** 28 of the 57 passages come from `tailieu.vn/tag/...` pages, which list several documents, so a passage cut from one may join text from more than one document. The best detector put 2 of these 28 (7%) and 5 of the other 29 (17%) above the 30% cap; after polishing, 12 of 28 and 12 of 29.
- **One AI wrote all variants.** Polished and generated text came from one frontier LLM with fixed prompts. Other models or prompts would give different numbers.
- **Web text is not a thesis PDF.** Passages are web copies of theses and articles, cleaned automatically, so some contain site blurbs. Human authorship is established by date (captured 2014–2021), not by checking each author.
- **Binoculars was calibrated on news.** Its failure here partly shows how a threshold set on one kind of text breaks on another, which is itself a warning for any tool calibrated on generic data.

## Deviations from the pre-registration

- The ICTU-branded demo listed in the plan turned out to be a student graduation project, not a university deployment; we describe it that way.
- Which output class means "AI" was confirmed for each classifier on the calibration set (generic news vs AI-written news) before scoring the test set. The 4-class model scored AI-written news *lower* than human news there; we still used it as its own demo code defines the classes.
- Target n was ≥ 50; we reached 57.
- Added after publication: the Binoculars threshold (0.8005) was set before a fix to `Binoculars.calibrate`. For 120 calibration passages the earlier version returned the lowest calibration score, which flags 0 of 120 rather than the planned 1%. The calibration scores were not kept, so the threshold could not be recomputed and the Binoculars row has not been re-scored. A corrected threshold would be slightly higher and would flag somewhat more text in all three conditions.

## Reproduce

```bash
pip install -e .
vifalseflag rebuild-corpus --manifest data/manifest.csv --out human.parquet   # rebuilds the 57 passages, checks hashes
# make P and G variants with any LLM (see vifalseflag/prompts.py), then:
vifalseflag score --docs docs.parquet --out segments.parquet --binoculars-threshold 0.8005
vifalseflag report --seg segments.parquet --out-dir results
```

Per-document scores (no text) are in `results/doc_ai_percent.csv`.
