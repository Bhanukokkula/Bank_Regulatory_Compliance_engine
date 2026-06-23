"""Phase 3: extraction eval against the hand-labeled gold set.

Matches predicted obligations to gold obligations by char-span IoU (within
the same section), then reports detection precision/recall/F1 and
field-level accuracy (modality, actor, obligation_type) on matched pairs.
No LLM involved - this runs entirely off the materialized obligation DB
and the gold JSON.
"""

import json
from dataclasses import dataclass
from pathlib import Path

from covenant.config import EVAL_DIR
from covenant.schemas import Obligation

GOLD_PATH = EVAL_DIR / "gold_obligations.json"
IOU_THRESHOLD = 0.5


def _span_iou(a: tuple[int, int], b: tuple[int, int]) -> float:
    a_start, a_end = a
    b_start, b_end = b
    inter_start = max(a_start, b_start)
    inter_end = min(a_end, b_end)
    intersection = max(0, inter_end - inter_start)
    union = (a_end - a_start) + (b_end - b_start) - intersection
    if union == 0:
        return 0.0
    return intersection / union


def load_gold(path: Path = GOLD_PATH) -> list[Obligation]:
    raw = json.loads(path.read_text())
    return [Obligation(**item) for item in raw]


@dataclass
class MatchedPair:
    gold: Obligation
    predicted: Obligation
    iou: float


@dataclass
class EvalResult:
    matched: list[MatchedPair]
    unmatched_gold: list[Obligation]  # false negatives
    unmatched_predicted: list[Obligation]  # false positives

    @property
    def precision(self) -> float:
        total_predicted = len(self.matched) + len(self.unmatched_predicted)
        return len(self.matched) / total_predicted if total_predicted else 0.0

    @property
    def recall(self) -> float:
        total_gold = len(self.matched) + len(self.unmatched_gold)
        return len(self.matched) / total_gold if total_gold else 0.0

    @property
    def f1(self) -> float:
        p, r = self.precision, self.recall
        return 2 * p * r / (p + r) if (p + r) else 0.0

    def field_accuracy(self, field: str, *, normalizer=None) -> float:
        if not self.matched:
            return 0.0
        norm = normalizer or _normalize_field
        correct = sum(
            1
            for m in self.matched
            if norm(getattr(m.gold, field)) == norm(getattr(m.predicted, field))
        )
        return correct / len(self.matched)


# Actor strings are free text and gold/predicted disagree heavily on surface form
# ("the bank" vs "A bank" vs "every bank" vs "a bank, or any director, officer,
# employee, or agent of any bank") even when they name the same real-world actor.
# Exact-string matching under-counts correct predictions; this groups both sides
# into a small set of actor categories before comparing. Genuinely wrong actors
# (the model naming a non-actor like "the CIP" or "the record" as who must act)
# are deliberately NOT normalized away - they fall through to a distinct
# "non_actor_error" bucket and count as wrong, because they are wrong.
_ACTOR_CATEGORY_PATTERNS = [
    ("usps", "postal service"),
    ("fincen", "fincen"),
    ("nonbank_agent", "agent, agency, branch, or office"),
    ("transmittor_institution", "transmittor"),
    ("recipient_institution", "recipient"),
    ("intermediary_institution", "intermediary"),
    ("requesting_institution", "requesting"),
    ("covered_financial_institution", "covered financial institution"),
    # "bank" must be checked before the regulator/authority patterns below:
    # phrases like "A bank regulated by a Federal functional regulator" name
    # the bank as the actor, with the regulator only mentioned as a modifier.
    ("bank", "bank"),
    ("financial_institution_general", "financial institution"),
    ("federal_regulator", "secretary"),
    ("federal_regulator", "federal functional regulator"),
    ("government_authority", "government authorit"),
    ("government_authority", "tribal"),
    ("non_actor_error", "cip"),
    ("non_actor_error", "record"),
    ("non_actor_error", "procedure"),
]


def normalize_actor(actor: str | None) -> str | None:
    if actor is None:
        return None
    text = actor.strip().lower()
    for category, keyword in _ACTOR_CATEGORY_PATTERNS:
        if keyword in text:
            return category
    return text  # no known category - compare verbatim as a fallback


def _normalize_field(value: str | None) -> str | None:
    if value is None:
        return None
    return value.strip().lower()


def match_obligations(
    gold: list[Obligation], predicted: list[Obligation], iou_threshold: float = IOU_THRESHOLD
) -> EvalResult:
    """Greedy highest-IoU-first one-to-one matching, scoped to same section."""
    candidates = []
    for gi, g in enumerate(gold):
        for pi, p in enumerate(predicted):
            if g.citation.section != p.citation.section:
                continue
            iou = _span_iou(
                (g.citation.char_start, g.citation.char_end),
                (p.citation.char_start, p.citation.char_end),
            )
            if iou >= iou_threshold:
                candidates.append((iou, gi, pi))

    candidates.sort(key=lambda c: c[0], reverse=True)

    matched_gold_idx: set[int] = set()
    matched_pred_idx: set[int] = set()
    matched: list[MatchedPair] = []
    for iou, gi, pi in candidates:
        if gi in matched_gold_idx or pi in matched_pred_idx:
            continue
        matched_gold_idx.add(gi)
        matched_pred_idx.add(pi)
        matched.append(MatchedPair(gold=gold[gi], predicted=predicted[pi], iou=iou))

    unmatched_gold = [g for i, g in enumerate(gold) if i not in matched_gold_idx]
    unmatched_predicted = [p for i, p in enumerate(predicted) if i not in matched_pred_idx]

    return EvalResult(
        matched=matched, unmatched_gold=unmatched_gold, unmatched_predicted=unmatched_predicted
    )


def run_extraction_eval(
    *, gold_path: Path = GOLD_PATH, predicted: list[Obligation] | None = None
) -> dict:
    """Returns a metrics dict with target + result for every metric, per

    constraint #4: never present a target as a measured result. `result` is
    populated here because this actually runs the comparison against real
    data - this function is what makes that number real.
    """
    from covenant.db import Store

    gold = load_gold(gold_path)
    if predicted is None:
        with Store() as store:
            predicted = store.list_obligations()

    result = match_obligations(gold, predicted)

    return {
        "gold_count": len(gold),
        "predicted_count": len(predicted),
        "matched_count": len(result.matched),
        "metrics": {
            "detection_precision": {"target": 0.85, "result": round(result.precision, 4)},
            "detection_recall": {"target": 0.85, "result": round(result.recall, 4)},
            "detection_f1": {"target": 0.85, "result": round(result.f1, 4)},
            "modality_accuracy": {
                "target": 0.90,
                "result": round(result.field_accuracy("modality"), 4),
            },
            "actor_accuracy_raw": {
                "target": 0.80,
                "result": round(result.field_accuracy("actor"), 4),
            },
            "actor_accuracy": {
                "target": 0.80,
                "result": round(result.field_accuracy("actor", normalizer=normalize_actor), 4),
            },
            "obligation_type_accuracy": {
                "target": 0.80,
                "result": round(result.field_accuracy("obligation_type"), 4),
            },
        },
        "false_negatives": [
            {"id": g.id, "section": g.citation.section, "verbatim_text": g.verbatim_text}
            for g in result.unmatched_gold
        ],
        "false_positives": [
            {"id": p.id, "section": p.citation.section, "verbatim_text": p.verbatim_text}
            for p in result.unmatched_predicted
        ],
    }
