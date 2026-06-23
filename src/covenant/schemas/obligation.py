from typing import Literal

from pydantic import BaseModel, Field

from covenant.schemas.citation import Citation

Modality = Literal["mandatory", "prohibited", "conditional", "permitted"]
ObligationType = Literal[
    "program", "reporting", "recordkeeping", "verification", "training", "other"
]


class Obligation(BaseModel):
    """A single discrete obligation extracted from a regulation."""

    id: str = Field(..., description="stable id, e.g. OBL-1020.220-003")
    citation: Citation
    verbatim_text: str = Field(..., description="exact text span the obligation is drawn from")
    actor: str = Field(..., description="who must act, e.g. the bank, the BSA officer")
    modality: Modality
    trigger: str | None = Field(None, description="condition under which it applies")
    action: str = Field(..., description="what must be done (normalized statement)")
    deadline: str | None = Field(None, description="timeframe if specified")
    obligation_type: ObligationType
    normalized_statement: str = Field(..., description="one-sentence canonical phrasing")
