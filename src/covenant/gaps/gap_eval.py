"""Phase 6 headline metric: gap detection evaluated against the seeded ground

truth in data/policy/seeded_gaps.json. No LLM call - reads the materialized
PolicyMapping rows and the seeded gap file.
"""

import json
from pathlib import Path

from covenant.config import POLICY_DIR
from covenant.db import Store

SEEDED_GAPS_PATH = POLICY_DIR / "seeded_gaps.json"
COVERAGE_LABELS = ("covered", "partial", "absent", "contradictory")


def load_seeded_gaps(path: Path = SEEDED_GAPS_PATH) -> dict[str, str]:
    """Returns {obligation_id: gap_type} for every obligation seeded as a gap.

    Obligations not present in this dict are ground-truth "covered".
    """
    entries = json.loads(path.read_text())
    return {e["obligation_id"]: e["gap_type"] for e in entries}


def run_gap_eval(*, seeded_gaps_path: Path = SEEDED_GAPS_PATH, db_path=None) -> dict:
    seeded = load_seeded_gaps(seeded_gaps_path)
    store_kwargs = {"db_path": db_path} if db_path is not None else {}

    with Store(**store_kwargs) as store:
        mappings = {m.obligation_id: m for m in store.list_policy_mappings()}
        all_obligation_ids = [o.id for o in store.list_obligations()]

    confusion: dict[str, dict[str, int]] = {
        truth: {pred: 0 for pred in COVERAGE_LABELS} for truth in COVERAGE_LABELS
    }

    false_positive_gaps = []  # ground truth covered, predicted a gap
    false_negative_gaps = []  # ground truth a seeded gap, predicted covered

    ground_truth_covered_count = 0
    seeded_gap_count = 0

    for obligation_id in all_obligation_ids:
        truth_label = seeded.get(obligation_id, "covered")
        mapping = mappings.get(obligation_id)
        predicted_label = mapping.coverage if mapping else "absent"

        confusion[truth_label][predicted_label] += 1

        if truth_label == "covered":
            ground_truth_covered_count += 1
            if predicted_label != "covered":
                false_positive_gaps.append(
                    {"obligation_id": obligation_id, "predicted": predicted_label}
                )
        else:
            seeded_gap_count += 1
            if predicted_label == "covered":
                false_negative_gaps.append({"obligation_id": obligation_id, "truth": truth_label})

    gap_fp_rate = (
        len(false_positive_gaps) / ground_truth_covered_count if ground_truth_covered_count else 0.0
    )
    gap_fn_rate = len(false_negative_gaps) / seeded_gap_count if seeded_gap_count else 0.0

    correct = sum(confusion[label][label] for label in COVERAGE_LABELS)
    total = sum(sum(row.values()) for row in confusion.values())
    coverage_label_accuracy = correct / total if total else 0.0

    return {
        "obligation_count": len(all_obligation_ids),
        "ground_truth_covered_count": ground_truth_covered_count,
        "seeded_gap_count": seeded_gap_count,
        "metrics": {
            "gap_false_positive_rate": {"target": 0.10, "result": round(gap_fp_rate, 4)},
            "gap_false_negative_rate": {"target": 0.10, "result": round(gap_fn_rate, 4)},
            "coverage_label_accuracy": {
                "target": 0.80,
                "result": round(coverage_label_accuracy, 4),
            },
        },
        "confusion_matrix": confusion,
        "false_positive_gaps": false_positive_gaps,
        "false_negative_gaps": false_negative_gaps,
    }
