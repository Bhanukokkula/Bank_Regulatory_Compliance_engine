from typing import Literal

from pydantic import BaseModel

Coverage = Literal["covered", "partial", "absent", "contradictory"]


class MappingClassification(BaseModel):
    """What we ask the LLM to emit for one obligation-vs-policy judgment.

    `evidence_indices` refer to the candidate list given in the prompt (1-based
    indices into the retrieved policy spans) - never free text - so the
    persisted PolicySpan evidence always has exact, pre-computed char offsets.
    """

    coverage: Coverage
    evidence_indices: list[int]
    confidence: float
    rationale: str
