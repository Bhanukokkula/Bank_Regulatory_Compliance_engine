"""Prints the Phase 7 QA eval report. Builds/reuses the Chroma index, then

runs the ~15-question gold set end to end (real Gemini calls, cached).
"""

import chromadb

from covenant.config import CHROMA_DIR
from covenant.qa.indexer import COLLECTION_NAME, build_regulation_index
from covenant.qa.qa_eval import run_qa_eval
from covenant.qa.retriever import HybridRetriever


def main() -> None:
    build_regulation_index()
    client_db = chromadb.PersistentClient(path=str(CHROMA_DIR))
    collection = client_db.get_collection(COLLECTION_NAME)
    retriever = HybridRetriever(collection)

    result = run_qa_eval(retriever=retriever)
    print(f"questions: {result['n']}")
    print()
    print(f"{'metric':<22} {'target':>8} {'result':>8}")
    for name, m in result["metrics"].items():
        print(f"{name:<22} {m['target']:>8.2f} {m['result']:>8.4f}")
    print()
    for d in result["details"]:
        status = "OK" if (d["citation_correct"] and d["answer_correct"]) else "MISS"
        print(f"[{status}] {d['id']} abstained={d['abstained']} (expected {d['should_abstain']})")


if __name__ == "__main__":
    main()
