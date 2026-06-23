from pydantic import BaseModel, Field, model_validator


class Citation(BaseModel):
    """Pointer to an exact character span inside a stored source document."""

    source: str = Field(..., description='e.g. "31 CFR 1020.220"')
    section: str
    subsection: str | None = None
    char_start: int = Field(..., ge=0)
    char_end: int = Field(..., ge=0)

    @model_validator(mode="after")
    def _check_span(self) -> "Citation":
        if self.char_end <= self.char_start:
            raise ValueError("char_end must be greater than char_start")
        return self
