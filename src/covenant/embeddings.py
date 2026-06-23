"""Shared sentence-transformers model loader. Embeddings only - never an LLM

call - used by both the policy mapping retriever (Phase 5) and the Q&A
retrieval surface (Phase 7).
"""

from sentence_transformers import SentenceTransformer

EMBEDDING_MODEL_NAME = "all-MiniLM-L6-v2"

_model: SentenceTransformer | None = None


def get_embedding_model() -> SentenceTransformer:
    global _model
    if _model is None:
        _model = SentenceTransformer(EMBEDDING_MODEL_NAME)
    return _model
