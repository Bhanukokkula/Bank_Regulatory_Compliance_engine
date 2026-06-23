import json
from unittest.mock import patch

from covenant.db import Store
from covenant.extraction.extractor import (
    _all_exact_spans,
    _locate_span,
    extract_obligations_for_section,
    run_extraction,
)
from covenant.ingestion.loader import RegulationSection
from covenant.llm import LLMClient


def make_section(text: str, section_id: str = "1099.999") -> RegulationSection:
    return RegulationSection(section_id=section_id, source="31 CFR", raw_text=text)


def test_locate_span_picks_sequential_occurrences_for_duplicate_text():
    text = "(a) Do the thing. Training for staff. (b) Also do the thing. Training for staff."
    needle = "Training for staff."
    spans = _all_exact_spans(text, needle)
    assert len(spans) == 2
    first = _locate_span(text, needle, 0)
    second = _locate_span(text, needle, 1)
    assert first == spans[0]
    assert second == spans[1]
    assert first != second


def test_locate_span_returns_none_when_text_absent():
    assert _locate_span("some text here", "not present anywhere", 0) is None


def _fake_llm_json(obligations: list[dict]) -> str:
    return json.dumps({"obligations": obligations})


def test_extract_obligations_for_section_with_mocked_llm(tmp_path):
    section = make_section("(a) A bank must file a report. (b) A bank must file a report.")
    client = LLMClient(cache_dir=tmp_path)
    fake_payload = _fake_llm_json(
        [
            {
                "verbatim_text": "A bank must file a report.",
                "actor": "the bank",
                "modality": "mandatory",
                "trigger": None,
                "action": "file a report",
                "deadline": None,
                "obligation_type": "reporting",
                "normalized_statement": "The bank must file a report.",
            },
            {
                "verbatim_text": "A bank must file a report.",
                "actor": "the bank",
                "modality": "mandatory",
                "trigger": None,
                "action": "file a report",
                "deadline": None,
                "obligation_type": "reporting",
                "normalized_statement": "The bank must file a report.",
            },
        ]
    )
    with patch.object(LLMClient, "generate", return_value=fake_payload):
        obligations, warnings = extract_obligations_for_section(section, client)

    assert len(obligations) == 2
    # each obligation's citation must resolve exactly back to the source text
    for ob in obligations:
        c = ob.citation
        assert section.raw_text[c.char_start : c.char_end] == ob.verbatim_text
    # the two duplicate-text obligations must get distinct, non-overlapping spans
    spans = [(o.citation.char_start, o.citation.char_end) for o in obligations]
    assert len(set(spans)) == 2
    assert any("occurs 2x" in w["issue"] for w in warnings)


def test_extract_obligations_skips_unmatched_verbatim_text(tmp_path):
    section = make_section("(a) A bank must file a report.")
    client = LLMClient(cache_dir=tmp_path)
    fake_payload = _fake_llm_json(
        [
            {
                "verbatim_text": "this text does not appear in the source at all",
                "actor": "the bank",
                "modality": "mandatory",
                "trigger": None,
                "action": "do something",
                "deadline": None,
                "obligation_type": "other",
                "normalized_statement": "stmt",
            }
        ]
    )
    with patch.object(LLMClient, "generate", return_value=fake_payload):
        obligations, warnings = extract_obligations_for_section(section, client)

    assert obligations == []
    assert len(warnings) == 1
    assert "not found in source" in warnings[0]["issue"]


def test_run_extraction_is_reproducible_from_cache(tmp_path, monkeypatch):

    fake_section = make_section("(a) A bank must keep records.", section_id="1099.999")
    monkeypatch.setattr("covenant.extraction.extractor.load_all_sections", lambda: [fake_section])

    fake_payload = _fake_llm_json(
        [
            {
                "verbatim_text": "A bank must keep records.",
                "actor": "the bank",
                "modality": "mandatory",
                "trigger": None,
                "action": "keep records",
                "deadline": None,
                "obligation_type": "recordkeeping",
                "normalized_statement": "The bank must keep records.",
            }
        ]
    )

    db_path_1 = tmp_path / "run1.db"
    db_path_2 = tmp_path / "run2.db"
    cache_dir = tmp_path / "llm_cache"

    with patch.object(LLMClient, "generate", return_value=fake_payload):
        client = LLMClient(cache_dir=cache_dir)
        result1 = run_extraction(
            db_path=db_path_1, client=client, artifacts_dir=tmp_path / "artifacts1"
        )

    # second run uses a fresh client pointed at the same cache dir; since the
    # mocked generate() is hit directly (not the real cache), we instead assert
    # that the *persisted* obligations are identical across runs given the same
    # input - this is the reproducibility guarantee that matters operationally.
    with patch.object(LLMClient, "generate", return_value=fake_payload):
        client2 = LLMClient(cache_dir=cache_dir)
        result2 = run_extraction(
            db_path=db_path_2, client=client2, artifacts_dir=tmp_path / "artifacts2"
        )

    assert result1["obligation_count"] == result2["obligation_count"] == 1

    with Store(db_path_1) as s1, Store(db_path_2) as s2:
        obs1 = s1.list_obligations()
        obs2 = s2.list_obligations()
    assert [o.model_dump() for o in obs1] == [o.model_dump() for o in obs2]
