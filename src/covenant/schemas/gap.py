from typing import Literal

from pydantic import BaseModel, Field

GapType = Literal["absent", "partial", "contradictory"]
Severity = Literal["high", "medium", "low"]


class Gap(BaseModel):
    """A flagged gap between an obligation and the internal policy."""

    obligation_id: str
    gap_type: GapType
    severity: Severity
    detail: str = Field(..., description="human-readable explanation of the gap")
