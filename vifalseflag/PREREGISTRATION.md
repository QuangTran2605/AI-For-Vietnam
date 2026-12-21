# Pre-registration: do free AI-% detectors wrongly flag Vietnamese academic writing?

Frozen 2026-12-21 (UTC), before any detector was run on the test set.

## Question

Vietnamese universities must issue AI-use rules by 30 Jun 2027 (Official Dispatch 9164/BGDĐT-GDĐH). At least one draft rule caps the "AI-generated share" of a submission at 30%, measured by "checking software". Turnitin's AI detector does not support Vietnamese, so the tools in reach are free or domestic ones.

We ask, in the policy's own unit: **what share of documents gets an "AI %" above the cap when**

- **H** the text is fully human (written before 2022, i.e. before ChatGPT);
- **P** the same human text was only polished by AI for grammar and wording (a use most draft rules allow);
- **G** the text was fully written by AI on the same topic (positive control: a detector that misses these is not detecting anything).

## Data

- **H:** Vietnamese academic passages (thesis chapters, journal articles, scientific reports) taken from Common Crawl snapshots dated 2013–2021, as filtered and released in FineWeb-2 (`vie_Latn`, ODC-By). Kept: pages on academic or document-sharing domains, 250–1,500 words after cleaning, academic register, one passage per URL, de-duplicated. Target n ≥ 50. Only ids/URLs are published, never the text.
- **P:** each H passage polished by an LLM with a fixed Vietnamese prompt: fix spelling, grammar and wording only; keep content, structure, terminology and length.
- **G:** for each H passage, an LLM writes a new passage on the same topic and length from the title/first sentence only.
- **Calibration set (for zero-shot detectors only):** generic Vietnamese web/news text from the same pre-2022 snapshots, never used in the test.

## Detectors (free and reachable today)

1. `toanoppa10012004/phobert-vietnamese-ai-detector` (backend of an ed-tech app)
2. `leanhtuan7e/vietnamese-ai-detector-model` (behind a university-branded demo, "ICTU-AI-Detector")
3. `kngann2201/vietnamese-ai-detection-v2` (PhoBERT-large)
4. `JuniorThanh/phobert-v2-vietnamese-news-ai-detection`
5. `bibbbu/multilingual-ai-human-detector_xlm-roberta-base` (en/zh/vi)
6. Binoculars-style zero-shot score with Qwen2.5-0.5B (base) / Qwen2.5-0.5B-Instruct, threshold set at 1% false-positive rate on the generic calibration set.

Classifiers are used as shipped (label "AI" probability > 0.5). Commercial web tools are not run (terms of use, no API); the kit accepts their scores by CSV.

## "AI %" of a document

Split into sentences, group consecutive sentences into segments of ≤ 120 words; score each segment; **AI % = share of the document's words that sit in segments flagged AI** (the way Turnitin-style reports work).

## Outcomes and decision rule (frozen)

Primary: share of documents with AI % > 30%, per detector and condition, with 95% Wilson intervals. Secondary: the same at 20% and 50% caps; mean AI %; segment-level AUROC H vs G.

- **Caps are unsafe (idea survives, build the audit kit):** at least one detector flags **> 2% of H** or **> 10% of P** documents above the 30% cap.
- **Caps are harmless (idea dies):** every detector stays at ≤ 2% for H and ≤ 10% for P.
- A detector that flags < 50% of G above the cap is reported as **not functional** for Vietnamese academic text, whatever its H rate.

Any deviation from this plan is listed in the results under "Deviations".
