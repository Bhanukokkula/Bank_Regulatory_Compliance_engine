"""Hybrid (semantic + keyword) retrieval over the regulation ChromaDB index.

Semantic score comes from Chroma's vector search (sentence-transformers
embeddings). Keyword score is a simple token-overlap ratio between the
question and each candidate's text - this catches exact-term matches
(deadlines, dollar amounts, section numbers) that embedding similarity
alone can under-weight. No LLM call in this module.
"""

import re
from dataclasses import dataclass

from covenant.embeddings import get_embedding_model
from covenant.schemas import Citation

_WORD_RE = re.compile(r"[a-z0-9]+")


def _tokenize(text: str) -> set[str]:
    return set(_WORD_RE.findall(text.lower()))


def _keyword_overlap(query_tokens: set[str], doc_text: str) -> float:
    if not query_tokens:
        return 0.0
    doc_tokens = _tokenize(doc_text)
    if not doc_tokens:
        return 0.0
    overlap = query_tokens & doc_tokens
    return len(overlap) / len(query_tokens)


@dataclass
class RetrievedChunk:
    text: str
    citation: Citation
    semantic_score: float
    keyword_score: float
    combined_score: float


class HybridRetriever:
    def __init__(self, collection, *, semantic_weight: float = 0.7, keyword_weight: float = 0.3):
        self.collection = collection
        self.model = get_embedding_model()
        self.semantic_weight = semantic_weight
        self.keyword_weight = keyword_weight

    def retrieve(self, question: str, k: int = 5, fetch_n: int = 15) -> list[RetrievedChunk]:
        query_embedding = self.model.encode([question], normalize_embeddings=True)[0].tolist()
        result = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=min(fetch_n, self.collection.count()),
        )

        query_tokens = _tokenize(question)
        chunks: list[RetrievedChunk] = []
        for doc, meta, distance in zip(
            result["documents"][0], result["metadatas"][0], result["distances"][0]
        ):
            semantic_score = 1.0 - distance / 2.0  # cosine distance in [0,2] -> similarity in [0,1]
            keyword_score = _keyword_overlap(query_tokens, doc)
            combined = self.semantic_weight * semantic_score + self.keyword_weight * keyword_score
            chunks.append(
                RetrievedChunk(
                    text=doc,
                    citation=Citation(
                        source=meta["source"],
                        section=meta["section"],
                        subsection=meta["subsection"] or None,
                        char_start=meta["char_start"],
                        char_end=meta["char_end"],
                    ),
                    semantic_score=semantic_score,
                    keyword_score=keyword_score,
                    combined_score=combined,
                )
            )

        chunks.sort(key=lambda c: c.combined_score, reverse=True)
        return chunks[:k]
