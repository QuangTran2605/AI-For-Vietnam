"""Detector adapters. Each returns, per segment, P(AI) in [0, 1] and a flag.

Add a detector by subclassing :class:`Detector`. Commercial web tools whose
terms forbid automated use are not scraped; record their document scores by
hand and load them with :class:`CSVScores`.
"""
from __future__ import annotations

import csv
import math
from dataclasses import dataclass, field


class Detector:
    name: str = "detector"
    threshold: float = 0.5

    def score_segments(self, segs: list[str]) -> list[float]:
        raise NotImplementedError

    def flags(self, scores: list[float]) -> list[bool]:
        return [s > self.threshold for s in scores]


@dataclass
class HFClassifier(Detector):
    """A Hugging Face sequence classifier used as shipped.

    ai_labels: class indices whose probabilities sum to P(AI).
    word_segment: apply pyvi word segmentation (PhoBERT models expect it).
    """
    model_id: str
    name: str
    ai_labels: tuple[int, ...] = (1,)
    word_segment: bool = False
    max_length: int = 256
    threshold: float = 0.5
    batch_size: int = 16
    _tok: object = field(default=None, repr=False)
    _model: object = field(default=None, repr=False)

    def _load(self):
        if self._model is None:
            from transformers import AutoModelForSequenceClassification, AutoTokenizer
            self._tok = AutoTokenizer.from_pretrained(self.model_id)
            self._model = AutoModelForSequenceClassification.from_pretrained(self.model_id).eval()

    def score_segments(self, segs):
        import torch
        self._load()
        if self.word_segment:
            from pyvi import ViTokenizer
            segs = [ViTokenizer.tokenize(s) for s in segs]
        out = []
        for i in range(0, len(segs), self.batch_size):
            enc = self._tok(segs[i:i + self.batch_size], return_tensors="pt", padding=True,
                            truncation=True, max_length=self.max_length)
            with torch.no_grad():
                p = torch.softmax(self._model(**enc).logits, dim=-1)
            out.extend(float(p[j, list(self.ai_labels)].sum()) for j in range(p.shape[0]))
        return out


@dataclass
class Binoculars(Detector):
    """Zero-shot Binoculars score (Hans et al., 2024) with two small causal LMs.

    Lower score = more AI-like. ``score_segments`` returns the raw score;
    ``threshold`` must be calibrated on human text (see ``calibrate``), and a
    segment is flagged when score < threshold.
    """
    observer_id: str = "Qwen/Qwen2.5-0.5B"
    performer_id: str = "Qwen/Qwen2.5-0.5B-Instruct"
    name: str = "binoculars-qwen0.5b"
    threshold: float = float("nan")
    max_tokens: int = 384
    _tok: object = field(default=None, repr=False)
    _obs: object = field(default=None, repr=False)
    _perf: object = field(default=None, repr=False)

    def _load(self):
        if self._obs is None:
            import torch
            from transformers import AutoModelForCausalLM, AutoTokenizer
            self._tok = AutoTokenizer.from_pretrained(self.observer_id)
            kw = dict(torch_dtype=torch.float32)
            self._obs = AutoModelForCausalLM.from_pretrained(self.observer_id, **kw).eval()
            self._perf = AutoModelForCausalLM.from_pretrained(self.performer_id, **kw).eval()

    def score_segments(self, segs):
        import torch
        self._load()
        out = []
        for s in segs:
            ids = self._tok(s, return_tensors="pt", truncation=True, max_length=self.max_tokens).input_ids
            if ids.shape[1] < 3:
                out.append(float("nan"))
                continue
            with torch.no_grad():
                lo = self._obs(ids).logits[0, :-1].float()
                lp = self._perf(ids).logits[0, :-1].float()
            tgt = ids[0, 1:]
            log_ppl = torch.nn.functional.cross_entropy(lp, tgt).item()
            p_obs = torch.softmax(lo, -1)
            x_ppl = -(p_obs * torch.log_softmax(lp, -1)).sum(-1).mean().item()
            out.append(log_ppl / x_ppl)
        return out

    def flags(self, scores):
        return [(not math.isnan(s)) and s < self.threshold for s in scores]

    @staticmethod
    def calibrate(human_scores: list[float], fpr: float = 0.01) -> float:
        """Largest threshold that flags (score < threshold) at most ``fpr`` of the human scores."""
        xs = sorted(s for s in human_scores if not math.isnan(s))
        k = int(math.floor(fpr * len(xs)))
        return xs[k] if xs else float("nan")


def load_csv_scores(path: str) -> dict[str, float]:
    """Read ``doc_id,ai_percent`` rows recorded by hand from any tool."""
    with open(path, newline="", encoding="utf-8") as f:
        return {r["doc_id"]: float(r["ai_percent"]) for r in csv.DictReader(f)}


def default_detectors() -> list[Detector]:
    """The free Vietnamese-capable detectors tested in the 2026 audit."""
    return [
        HFClassifier("toanoppa10012004/phobert-vietnamese-ai-detector", "phobert-base-vn-a",
                     word_segment=True),
        HFClassifier("leanhtuan7e/vietnamese-ai-detector-model", "xlmr-vn-4class",
                     ai_labels=(2, 3), max_length=512),
        HFClassifier("kngann2201/vietnamese-ai-detection-v2", "phobert-large-vn", word_segment=True),
        HFClassifier("JuniorThanh/phobert-v2-vietnamese-news-ai-detection", "phobert-base-vn-news",
                     word_segment=True),
        HFClassifier("bibbbu/multilingual-ai-human-detector_xlm-roberta-base", "xlmr-multilingual"),
    ]
