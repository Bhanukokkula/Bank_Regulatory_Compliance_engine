from covenant.db import Store
from covenant.schemas import Citation, Gap, Obligation, PolicyMapping, PolicySpan


def make_obligation(i: int) -> Obligation:
    return Obligation(
        id=f"OBL-{i}",
        citation=Citation(
            source="31 CFR 1020.220", section="1020.220", char_start=i, char_end=i + 10
        ),
        verbatim_text=f"text {i}",
        actor="the bank",
        modality="mandatory",
        action=f"action {i}",
        obligation_type="program",
        normalized_statement=f"stmt {i}",
    )


def test_obligations_persist_and_count(tmp_path):
    db_path = tmp_path / "test.db"
    with Store(db_path) as store:
        for i in range(5):
            store.upsert_obligation(make_obligation(i))
        assert store.count_obligations() == 5
        assert len(store.list_obligations()) == 5

    # reopen and confirm durability (no LLM, no re-extraction needed)
    with Store(db_path) as store2:
        assert store2.count_obligations() == 5
        fetched = store2.get_obligation("OBL-2")
        assert fetched is not None
        assert fetched.verbatim_text == "text 2"


def test_upsert_obligation_is_idempotent(tmp_path):
    db_path = tmp_path / "test.db"
    with Store(db_path) as store:
        store.upsert_obligation(make_obligation(0))
        updated = make_obligation(0)
        updated.action = "a different action"
        store.upsert_obligation(updated)
        assert store.count_obligations() == 1
        assert store.get_obligation("OBL-0").action == "a different action"


def test_policy_mapping_and_gap_round_trip(tmp_path):
    db_path = tmp_path / "test.db"
    with Store(db_path) as store:
        store.upsert_obligation(make_obligation(0))
        mapping = PolicyMapping(
            obligation_id="OBL-0",
            coverage="absent",
            confidence=0.9,
            rationale="no mention in policy",
            policy_evidence=[
                PolicySpan(doc_id="policy-v1", char_start=0, char_end=20, text="irrelevant span")
            ],
        )
        store.upsert_policy_mapping(mapping)
        fetched = store.get_policy_mapping("OBL-0")
        assert fetched.coverage == "absent"
        assert len(fetched.policy_evidence) == 1

        gap = Gap(
            obligation_id="OBL-0", gap_type="absent", severity="high", detail="missing entirely"
        )
        store.upsert_gap(gap)
        gaps = store.list_gaps()
        assert len(gaps) == 1
        assert gaps[0].severity == "high"


def test_mirror_to_json(tmp_path):
    db_path = tmp_path / "test.db"
    json_path = tmp_path / "mirror.json"
    with Store(db_path) as store:
        store.upsert_obligation(make_obligation(0))
        store.mirror_to_json(json_path)
    assert json_path.exists()
    import json

    payload = json.loads(json_path.read_text())
    assert len(payload["obligations"]) == 1
