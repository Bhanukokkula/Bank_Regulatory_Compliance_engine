from typing import Literal

from pydantic import BaseModel

Modality = Literal["mandatory", "prohibited", "conditional", "permitted"]
ObligationType = Literal[
    "program", "reporting", "recordkeeping", "verification", "training", "other"
]


class ExtractedObligation(BaseModel):
    """What we ask the LLM to emit for one obligation. No citation here -

    char offsets are computed deterministically afterward by locating
    `verbatim_text` in the section's raw text, never trusted from the model.
    """

    verbatim_text: str
    actor: str
    modality: Modality
    trigger: str | None = None
    action: str
    deadline: str | None = None
    obligation_type: ObligationType
    normalized_statement: str


class ExtractedObligationList(BaseModel):
    obligations: list[ExtractedObligation]
