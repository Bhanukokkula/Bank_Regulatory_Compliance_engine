import json
from unittest.mock import patch

import chromadb

from covenant.llm import LLMClient
from covenant.qa.generator import RETRIEVAL_CONFIDENCE_THRESHOLD, answer_question
from covenant.qa.retriever import HybridRetriever, _keyword_overlap, _tokenize


def make_collection(tmp_path, docs_with_meta):
    from covenant.embeddings import get_embedding_model

    client = chromadb.PersistentClient(path=str(tmp_path / "chroma"))
    collection = client.get_or_create_collection("test")
    model = get_embedding_model()
    ids = [f"id-{i}" for i in range(len(docs_with_meta))]
    texts = [d["text"] for d in docs_with_meta]
    metas = [d["meta"] for d in docs_with_meta]
    embeddings = model.encode(texts, normalize_embeddings=True).tolist()
    collection.add(ids=ids, documents=texts, metadatas=metas, embeddings=embeddings)
    return collection


def test_tokenize_lowercases_and_strips_punctuation():
    assert _tokenize("The Bank's CIP, requirement!") == {"the", "bank", "s", "cip", "requirement"}


def test_keyword_overlap_full_match_is_one():
    assert _keyword_overlap({"bank", "report"}, "the bank must file a report") == 1.0


def test_keyword_overlap_no_match_is_zero():
    assert _keyword_overlap({"xyz"}, "the bank must file a report") == 0.0


def test_keyword_overlap_empty_query_is_zero():
    assert _keyword_overlap(set(), "anything") == 0.0


def test_hybrid_retriever_returns_citations_with_correct_metadata(tmp_path):
    collection = make_collection(
        tmp_path,
        [
            {
                "text": "Banks must file a Suspicious Activity Report within 30 days.",
                "meta": {
                    "source": "31 CFR",
                    "section": "1020.320",
                    "subsection": "",
                    "char_start": 0,
                    "char_end": 60,
                },
            },
            {
                "text": "The cafeteria menu changes weekly.",
                "meta": {
                    "source": "31 CFR",
                    "section": "9999.999",
                    "subsection": "",
                    "char_start": 0,
                    "char_end": 35,
                },
            },
        ],
    )
    retriever = HybridRetriever(collection)
    results = retriever.retrieve("How many days to file a SAR?", k=2)
    assert results[0].citation.section == "1020.320"
    assert results[0].combined_score >= results[1].combined_score


def test_answer_question_abstains_when_retrieval_confidence_is_low(tmp_path):
    collection = make_collection(
        tmp_path,
        [
            {
                "text": "The cafeteria menu changes weekly.",
                "meta": {
                    "source": "31 CFR",
                    "section": "9999.999",
                    "subsection": "",
                    "char_start": 0,
                    "char_end": 35,
                },
            }
        ],
    )
    retriever = HybridRetriever(collection)
    client = LLMClient(cache_dir=tmp_path / "llm_cache")

    # force low confidence regardless of actual embedding similarity, to
    # isolate the pre-LLM abstention gate from retrieval behavior
    with patch.object(HybridRetriever, "retrieve") as mock_retrieve:
        from covenant.qa.retriever import RetrievedChunk
        from covenant.schemas import Citation

        mock_retrieve.return_value = [
            RetrievedChunk(
                text="irrelevant",
                citation=Citation(source="31 CFR", section="1.1", char_start=0, char_end=10),
                semantic_score=0.1,
                keyword_score=0.0,
                combined_score=RETRIEVAL_CONFIDENCE_THRESHOLD - 0.01,
            )
        ]
        with patch.object(LLMClient, "generate") as mock_generate:
            result = answer_question("what is the capital of France?", retriever, client)
            mock_generate.assert_not_called()  # never call the LLM on weak retrieval

    assert result.abstained is True
    assert result.citations == []


def test_answer_question_resolves_citation_indices_to_exact_spans(tmp_path):
    collection = make_collection(
        tmp_path,
        [
            {
                "text": "Banks must file a Suspicious Activity Report within 30 days.",
                "meta": {
                    "source": "31 CFR",
                    "section": "1020.320",
                    "subsection": "",
                    "char_start": 100,
                    "char_end": 160,
                },
            }
        ],
    )
    retriever = HybridRetriever(collection)
    client = LLMClient(cache_dir=tmp_path / "llm_cache")

    fake_payload = json.dumps(
        {"abstain": False, "answer": "30 calendar days.", "citation_indices": [1]}
    )
    with patch.object(LLMClient, "generate", return_value=fake_payload):
        result = answer_question("How many days to file a SAR?", retriever, client)

    assert result.abstained is False
    assert len(result.citations) == 1
    assert result.citations[0].char_start == 100
    assert result.citations[0].char_end == 160


def test_answer_question_llm_self_abstain_path(tmp_path):
    collection = make_collection(
        tmp_path,
        [
            {
                "text": "Banks must file a Suspicious Activity Report within 30 days.",
                "meta": {
                    "source": "31 CFR",
                    "section": "1020.320",
                    "subsection": "",
                    "char_start": 0,
                    "char_end": 60,
                },
            }
        ],
    )
    retriever = HybridRetriever(collection)
    client = LLMClient(cache_dir=tmp_path / "llm_cache")

    fake_payload = json.dumps({"abstain": True, "answer": "", "citation_indices": []})
    with patch.object(LLMClient, "generate", return_value=fake_payload):
        result = answer_question("How many days to file a SAR?", retriever, client)

    assert result.abstained is True
    assert result.citations == []
