import json

from covenant.config import REPO_ROOT
from covenant.ingestion import load_policy, segment_policy


def test_policy_loads_and_is_nonempty():
    doc = load_policy()
    assert doc.doc_id == "internal_aml_policy"
    assert len(doc.raw_text) > 0


def test_policy_segments_round_trip_to_exact_source_offsets():
    doc = load_policy()
    segments = segment_policy(doc)
    assert len(segments) > 0
    for seg in segments:
        span = seg.span
        assert doc.raw_text[span.char_start : span.char_end] == span.text
        assert span.doc_id == doc.doc_id


def test_policy_segments_are_non_overlapping_and_ordered():
    doc = load_policy()
    segments = segment_policy(doc)
    for prev, nxt in zip(segments, segments[1:]):
        assert prev.span.char_end <= nxt.span.char_start


def test_policy_segments_have_unique_ids():
    doc = load_policy()
    segments = segment_policy(doc)
    ids = [s.id for s in segments]
    assert len(ids) == len(set(ids))


def test_policy_mentions_seeded_contradiction_threshold():
    doc = load_policy()
    # The policy deliberately states a CTR threshold that contradicts the
    # regulation's $10,000 threshold - this locks in the seeded contradiction
    # so a future edit can't silently "fix" it out of the policy text.
    assert "$15,000" in doc.raw_text


def test_policy_never_mentions_beneficial_ownership():
    doc = load_policy()
    # The policy deliberately omits beneficial ownership entirely (seeded
    # absent gap) - lock in that the word never appears in the text.
    assert "beneficial owner" not in doc.raw_text.lower()


def test_seeded_gaps_reference_real_obligation_ids():
    from covenant.db import Store

    seeded_gaps_path = REPO_ROOT / "data" / "policy" / "seeded_gaps.json"
    gaps = json.loads(seeded_gaps_path.read_text())
    assert len(gaps) > 0

    with Store() as store:
        known_ids = {o.id for o in store.list_obligations()}

    for gap in gaps:
        assert gap["obligation_id"] in known_ids
        assert gap["gap_type"] in ("absent", "partial", "contradictory")
        assert gap["severity"] in ("high", "medium", "low")


def test_seeded_gaps_have_no_duplicate_obligation_ids():
    seeded_gaps_path = REPO_ROOT / "data" / "policy" / "seeded_gaps.json"
    gaps = json.loads(seeded_gaps_path.read_text())
    ids = [g["obligation_id"] for g in gaps]
    assert len(ids) == len(set(ids))
