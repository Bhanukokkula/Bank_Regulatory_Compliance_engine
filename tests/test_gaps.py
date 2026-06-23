import json

from covenant.db import Store
from covenant.gaps.detector import derive_gap, run_gap_detection
from covenant.gaps.gap_eval import run_gap_eval
from covenant.schemas import Citation, Obligation, PolicyMapping


def make_obligation(i: int, modality: str = "mandatory") -> Obligation:
    return Obligation(
        id=f"OBL-1.1-{i:03d}",
        citation=Citation(source="31 CFR", section="1.1", char_start=i, char_end=i + 10),
        verbatim_text="text",
        actor="the bank",
        modality=modality,
        action="do something",
        obligation_type="program",
        normalized_statement="stmt",
    )


def make_mapping(obligation_id: str, coverage: str) -> PolicyMapping:
    return PolicyMapping(
        obligation_id=obligation_id, coverage=coverage, confidence=0.9, rationale="r"
    )


def test_derive_gap_returns_none_for_covered():
    ob = make_obligation(0)
    mapping = make_mapping(ob.id, "covered")
    assert derive_gap(ob, mapping) is None


def test_derive_gap_contradictory_is_always_high_severity():
    ob = make_obligation(0, modality="permitted")
    mapping = make_mapping(ob.id, "contradictory")
    gap = derive_gap(ob, mapping)
    assert gap.severity == "high"
    assert gap.gap_type == "contradictory"


def test_derive_gap_absent_mandatory_is_high_severity():
    ob = make_obligation(0, modality="mandatory")
    mapping = make_mapping(ob.id, "absent")
    gap = derive_gap(ob, mapping)
    assert gap.severity == "high"


def test_derive_gap_absent_permitted_is_medium_severity():
    ob = make_obligation(0, modality="permitted")
    mapping = make_mapping(ob.id, "absent")
    gap = derive_gap(ob, mapping)
    assert gap.severity == "medium"


def test_derive_gap_partial_is_medium_severity():
    ob = make_obligation(0, modality="mandatory")
    mapping = make_mapping(ob.id, "partial")
    gap = derive_gap(ob, mapping)
    assert gap.severity == "medium"


def test_run_gap_detection_persists_gaps_for_non_covered_mappings(tmp_path):
    db_path = tmp_path / "test.db"
    with Store(db_path) as store:
        ob1 = make_obligation(0)
        ob2 = make_obligation(1)
        store.upsert_obligation(ob1)
        store.upsert_obligation(ob2)
        store.upsert_policy_mapping(make_mapping(ob1.id, "covered"))
        store.upsert_policy_mapping(make_mapping(ob2.id, "absent"))

    result = run_gap_detection(db_path=db_path)
    assert result["gaps_written"] == 1

    with Store(db_path) as store:
        gaps = store.list_gaps()
    assert len(gaps) == 1
    assert gaps[0].obligation_id == ob2.id


def test_run_gap_eval_perfect_predictions_score_zero_fp_fn(tmp_path):
    db_path = tmp_path / "test.db"
    seeded_path = tmp_path / "seeded_gaps.json"

    ob_covered = make_obligation(0)
    ob_absent = make_obligation(1)

    with Store(db_path) as store:
        store.upsert_obligation(ob_covered)
        store.upsert_obligation(ob_absent)
        store.upsert_policy_mapping(make_mapping(ob_covered.id, "covered"))
        store.upsert_policy_mapping(make_mapping(ob_absent.id, "absent"))

    seeded_path.write_text(
        json.dumps(
            [
                {
                    "obligation_id": ob_absent.id,
                    "gap_type": "absent",
                    "severity": "high",
                    "rationale": "x",
                }
            ]
        )
    )

    result = run_gap_eval(seeded_gaps_path=seeded_path, db_path=db_path)
    assert result["metrics"]["gap_false_positive_rate"]["result"] == 0.0
    assert result["metrics"]["gap_false_negative_rate"]["result"] == 0.0
    assert result["metrics"]["coverage_label_accuracy"]["result"] == 1.0


def test_run_gap_eval_detects_false_positive_and_false_negative(tmp_path):
    db_path = tmp_path / "test.db"
    seeded_path = tmp_path / "seeded_gaps.json"

    ob_should_be_covered = make_obligation(0)  # seeded covered, but predicted absent -> FP
    ob_should_be_gap = make_obligation(1)  # seeded absent, but predicted covered -> FN

    with Store(db_path) as store:
        store.upsert_obligation(ob_should_be_covered)
        store.upsert_obligation(ob_should_be_gap)
        store.upsert_policy_mapping(make_mapping(ob_should_be_covered.id, "absent"))
        store.upsert_policy_mapping(make_mapping(ob_should_be_gap.id, "covered"))

    seeded_path.write_text(
        json.dumps(
            [
                {
                    "obligation_id": ob_should_be_gap.id,
                    "gap_type": "absent",
                    "severity": "high",
                    "rationale": "x",
                }
            ]
        )
    )

    result = run_gap_eval(seeded_gaps_path=seeded_path, db_path=db_path)
    assert result["metrics"]["gap_false_positive_rate"]["result"] == 1.0
    assert result["metrics"]["gap_false_negative_rate"]["result"] == 1.0
    assert len(result["false_positive_gaps"]) == 1
    assert len(result["false_negative_gaps"]) == 1


def test_run_gap_eval_end_to_end_against_real_data():
    result = run_gap_eval()
    assert result["obligation_count"] > 0
    assert result["seeded_gap_count"] > 0
    for metric in result["metrics"].values():
        assert metric["result"] is not None
        assert 0.0 <= metric["result"] <= 1.0
