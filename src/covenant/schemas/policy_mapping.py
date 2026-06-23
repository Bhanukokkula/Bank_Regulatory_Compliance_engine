from typing import Literal

from pydantic import BaseModel, Field

Coverage = Literal["covered", "partial", "absent", "contradictory"]


class PolicySpan(BaseModel):
    """A span inside the internal policy document supporting a coverage judgment."""

    doc_id: str = Field(..., description="policy document identifier")
    char_start: int = Field(..., ge=0)
    char_end: int = Field(..., ge=0)
    text: str


class PolicyMapping(BaseModel):
    """Result of mapping one obligation against the internal policy corpus."""

    obligation_id: str
    coverage: Coverage
    policy_evidence: list[PolicySpan] = Field(default_factory=list)
    confidence: float = Field(..., ge=0.0, le=1.0)
    rationale: str
