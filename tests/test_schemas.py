import pytest
from pydantic import ValidationError

from covenant.schemas import Citation, Gap, Obligation, PolicyMapping, PolicySpan


def make_citation(**overrides):
    defaults = dict(source="31 CFR 1020.220", section="1020.220", char_start=0, char_end=10)
    defaults.update(overrides)
    return Citation(**defaults)


def test_citation_rejects_zero_width_span():
    with pytest.raises(ValidationError):
        make_citation(char_start=5, char_end=5)


def test_citation_rejects_inverted_span():
    with pytest.raises(ValidationError):
        make_citation(char_start=10, char_end=5)


def test_obligation_round_trip():
    obligation = Obligation(
        id="OBL-1020.220-001",
        citation=make_citation(),
        verbatim_text="A bank must implement a Customer Identification Program.",
        actor="the bank",
        modality="mandatory",
        trigger=None,
        action="implement a Customer Identification Program",
        deadline=None,
        obligation_type="program",
        normalized_statement="The bank must implement a CIP.",
    )
    dumped = obligation.model_dump()
    assert Obligation(**dumped) == obligation


def test_obligation_rejects_invalid_modality():
    with pytest.raises(ValidationError):
        Obligation(
            id="OBL-1",
            citation=make_citation(),
            verbatim_text="text",
            actor="the bank",
            modality="optional",  # invalid
            action="do something",
            obligation_type="program",
            normalized_statement="stmt",
        )


def test_policy_mapping_confidence_bounds():
    with pytest.raises(ValidationError):
        PolicyMapping(
            obligation_id="OBL-1",
            coverage="covered",
            confidence=1.5,
            rationale="bad confidence",
        )


def test_policy_mapping_with_evidence():
    mapping = PolicyMapping(
        obligation_id="OBL-1",
        coverage="partial",
        confidence=0.6,
        rationale="covers identification but not verification",
        policy_evidence=[
            PolicySpan(doc_id="policy-v1", char_start=10, char_end=50, text="some span")
        ],
    )
    assert mapping.policy_evidence[0].doc_id == "policy-v1"


def test_gap_schema():
    gap = Gap(
        obligation_id="OBL-1",
        gap_type="absent",
        severity="high",
        detail="policy never mentions beneficial ownership refresh",
    )
    assert gap.severity == "high"
