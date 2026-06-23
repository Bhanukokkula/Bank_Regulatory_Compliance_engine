import json
from unittest.mock import patch

from covenant.ingestion.policy_segmenter import PolicySegment
from covenant.llm import LLMClient
from covenant.mapping.mapper import map_obligation
from covenant.mapping.retriever import PolicyRetriever, RetrievedSpan
from covenant.schemas import Citation, Obligation, PolicySpan


def make_obligation(i: int = 0) -> Obligation:
    return Obligation(
        id=f"OBL-1.1-{i:03d}",
        citation=Citation(source="31 CFR", section="1.1", char_start=i, char_end=i + 10),
        verbatim_text="the bank must do the thing",
        actor="the bank",
        modality="mandatory",
        action="do the thing",
        obligation_type="program",
        normalized_statement="The bank must do the thing.",
    )


def make_segment(i: int, text: str) -> PolicySegment:
    return PolicySegment(
        id=f"PSEG-test-{i:03d}",
        span=PolicySpan(
            doc_id="test-policy", char_start=i * 100, char_end=i * 100 + len(text), text=text
        ),
    )


class FakeRetriever:
    def __init__(self, segments):
        self.segments = segments

    def retrieve(self, query_text, k=6):
        return [RetrievedSpan(segment=s, score=1.0) for s in self.segments[:k]]


def test_map_obligation_resolves_evidence_indices_to_exact_spans(tmp_path):
    segments = [make_segment(0, "The bank does the thing."), make_segment(1, "Unrelated text.")]
    retriever = FakeRetriever(segments)
    client = LLMClient(cache_dir=tmp_path)

    fake_payload = json.dumps(
        {
            "coverage": "covered",
            "evidence_indices": [1],
            "confidence": 0.95,
            "rationale": "Policy excerpt 1 covers this duty.",
        }
    )
    with patch.object(LLMClient, "generate", return_value=fake_payload):
        mapping = map_obligation(make_obligation(), retriever, client)

    assert mapping.coverage == "covered"
    assert len(mapping.policy_evidence) == 1
    assert mapping.policy_evidence[0].text == "The bank does the thing."
    assert mapping.confidence == 0.95


def test_map_obligation_ignores_out_of_range_evidence_indices(tmp_path):
    segments = [make_segment(0, "Some text.")]
    retriever = FakeRetriever(segments)
    client = LLMClient(cache_dir=tmp_path)

    fake_payload = json.dumps(
        {
            "coverage": "absent",
            "evidence_indices": [99],  # out of range - must be dropped, not crash
            "confidence": 0.8,
            "rationale": "No relevant policy text found.",
        }
    )
    with patch.object(LLMClient, "generate", return_value=fake_payload):
        mapping = map_obligation(make_obligation(), retriever, client)

    assert mapping.coverage == "absent"
    assert mapping.policy_evidence == []


def test_map_obligation_clamps_confidence_to_valid_range(tmp_path):
    segments = [make_segment(0, "Some text.")]
    retriever = FakeRetriever(segments)
    client = LLMClient(cache_dir=tmp_path)

    fake_payload = json.dumps(
        {
            "coverage": "contradictory",
            "evidence_indices": [],
            "confidence": 1.5,  # out of range - must be clamped
            "rationale": "Policy contradicts the obligation.",
        }
    )
    with patch.object(LLMClient, "generate", return_value=fake_payload):
        mapping = map_obligation(make_obligation(), retriever, client)

    assert mapping.confidence == 1.0


def test_policy_retriever_ranks_by_similarity():
    doc_segments = [
        PolicySegment(
            id="PSEG-1",
            span=PolicySpan(
                doc_id="d", char_start=0, char_end=30, text="The bank files SAR reports."
            ),
        ),
        PolicySegment(
            id="PSEG-2",
            span=PolicySpan(
                doc_id="d", char_start=30, char_end=60, text="The cafeteria menu changes weekly."
            ),
        ),
    ]
    retriever = PolicyRetriever(doc_segments)
    results = retriever.retrieve("suspicious activity report filing", k=2)
    assert results[0].segment.id == "PSEG-1"
    assert results[0].score >= results[1].score
