"""Phase 7: cited Q&A answer generation over the regulation.

Two-layer abstention: (1) if hybrid retrieval's best match is below
RETRIEVAL_CONFIDENCE_THRESHOLD, abstain without ever calling the LLM: there
is nothing trustworthy to ground an answer in. (2) Otherwise ask Gemini to
answer using only the retrieved excerpts, and to abstain itself if none of
them actually support an answer. Citations are always resolved by index
into the retrieved set, never re-quoted by the model, so every citation is
an exact, pre-existing char span.
"""

from dataclasses import dataclass

from covenant.llm import LLMClient
from covenant.qa.llm_schema import QAAnswer
from covenant.qa.retriever import HybridRetriever, RetrievedChunk
from covenant.schemas import Citation

RETRIEVAL_CONFIDENCE_THRESHOLD = 0.25

SYSTEM_PROMPT = (
    "You are a compliance research assistant answering questions about "
    "U.S. financial regulation (31 CFR / BSA-AML rules). You are given a "
    "question and a numbered list of excerpts retrieved from the "
    "regulation. Answer using ONLY information in the excerpts - do not "
    "use outside knowledge. Cite every excerpt you relied on by its number. "
    "If the excerpts do not contain enough information to answer "
    "confidently, set abstain=true and leave the answer empty rather than "
    "guessing."
)

ABSTENTION_MESSAGE = (
    "I don't have a sufficiently grounded passage in the indexed regulation "
    "to answer this question confidently, so I'm not going to guess."
)


@dataclass
class QAResult:
    question: str
    abstained: bool
    answer: str
    citations: list[Citation]
    retrieval_top_score: float


def _build_prompt(question: str, chunks: list[RetrievedChunk]) -> str:
    excerpt_lines = "\n".join(
        f"[{i + 1}] ({c.citation.source} {c.citation.section}) {c.text}"
        for i, c in enumerate(chunks)
    )
    return (
        f"QUESTION: {question}\n\n"
        f"RETRIEVED EXCERPTS:\n{excerpt_lines}\n\n"
        "Return your answer and the citation_indices (1-based) of the "
        "excerpts that support it."
    )


def answer_question(
    question: str,
    retriever: HybridRetriever,
    client: LLMClient,
    *,
    k: int = 5,
    confidence_threshold: float = RETRIEVAL_CONFIDENCE_THRESHOLD,
) -> QAResult:
    chunks = retriever.retrieve(question, k=k)
    top_score = chunks[0].combined_score if chunks else 0.0

    if not chunks or top_score < confidence_threshold:
        return QAResult(
            question=question,
            abstained=True,
            answer=ABSTENTION_MESSAGE,
            citations=[],
            retrieval_top_score=top_score,
        )

    prompt = _build_prompt(question, chunks)
    raw_json = client.generate(prompt, system=SYSTEM_PROMPT, response_schema=QAAnswer)
    parsed = QAAnswer.model_validate_json(raw_json)

    if parsed.abstain or not parsed.citation_indices:
        return QAResult(
            question=question,
            abstained=True,
            answer=ABSTENTION_MESSAGE,
            citations=[],
            retrieval_top_score=top_score,
        )

    citations = [chunks[i - 1].citation for i in parsed.citation_indices if 1 <= i <= len(chunks)]
    if not citations:
        return QAResult(
            question=question,
            abstained=True,
            answer=ABSTENTION_MESSAGE,
            citations=[],
            retrieval_top_score=top_score,
        )

    return QAResult(
        question=question,
        abstained=False,
        answer=parsed.answer,
        citations=citations,
        retrieval_top_score=top_score,
    )
