"""Builds the ChromaDB index over regulation segments (Phase 1 output).

Embeddings only - sentence-transformers, no LLM call. The index just makes
the already-segmented, already-cited regulation text retrievable; every
chunk's citation was computed deterministically back in Phase 1.
"""

import chromadb

from covenant.config import CHROMA_DIR
from covenant.embeddings import get_embedding_model
from covenant.ingestion import load_all_sections, segment_section

COLLECTION_NAME = "regulation_segments"


def build_regulation_index(persist_dir=CHROMA_DIR, *, reset: bool = False):
    client = chromadb.PersistentClient(path=str(persist_dir))
    if reset:
        try:
            client.delete_collection(COLLECTION_NAME)
        except Exception:
            pass
    collection = client.get_or_create_collection(COLLECTION_NAME)

    if collection.count() > 0 and not reset:
        return collection

    model = get_embedding_model()
    ids, documents, metadatas = [], [], []
    for section in load_all_sections():
        for seg in segment_section(section):
            ids.append(seg.id)
            documents.append(seg.text)
            metadatas.append(
                {
                    "source": seg.citation.source,
                    "section": seg.citation.section,
                    "subsection": seg.citation.subsection or "",
                    "char_start": seg.citation.char_start,
                    "char_end": seg.citation.char_end,
                }
            )

    embeddings = model.encode(documents, normalize_embeddings=True).tolist()
    collection.add(ids=ids, documents=documents, metadatas=metadatas, embeddings=embeddings)
    return collection
