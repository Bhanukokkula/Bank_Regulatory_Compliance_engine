from pydantic import BaseModel


class QAAnswer(BaseModel):
    """LLM output for one question. `citation_indices` refer to the numbered

    candidate excerpts given in the prompt (1-based) - never free text - so
    every persisted citation has an exact, pre-computed char span.
    """

    abstain: bool
    answer: str
    citation_indices: list[int]
