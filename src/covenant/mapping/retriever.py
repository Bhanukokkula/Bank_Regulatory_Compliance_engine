"""Embedding-based retrieval of candidate policy spans for a given obligation.

sentence-transformers only - no LLM call here. This narrows the policy
document down to a handful of plausibly-relevant spans before the LLM
(Gemini) makes the actual coverage judgment in mapper.py.
"""

from dataclasses import dataclass

import numpy as np
from sentence_transformers import SentenceTransformer

from covenant.embeddings import get_embedding_model
from covenant.ingestion.policy_segmenter import PolicySegment


@dataclass
class RetrievedSpan:
    segment: PolicySegment
    score: float


class PolicyRetriever:
    """Embeds policy segments once, then ranks them against obligation text."""

    def __init__(self, segments: list[PolicySegment], model: SentenceTransformer | None = None):
        self.segments = segments
        self.model = model or get_embedding_model()
        texts = [s.span.text for s in segments]
        embeddings = (
            self.model.encode(texts, normalize_embeddings=True) if texts else np.zeros((0, 1))
        )
        self.embeddings = np.asarray(embeddings)

    def retrieve(self, query_text: str, k: int = 6) -> list[RetrievedSpan]:
        if not self.segments:
            return []
        query_emb = self.model.encode([query_text], normalize_embeddings=True)[0]
        scores = self.embeddings @ query_emb
        top_indices = np.argsort(-scores)[:k]
        return [
            RetrievedSpan(segment=self.segments[i], score=float(scores[i])) for i in top_indices
        ]
