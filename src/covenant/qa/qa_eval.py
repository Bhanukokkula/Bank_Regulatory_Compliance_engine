"""Phase 7 QA eval against eval/qa_gold.json (~15 hand-written Q/A pairs).

Citation precision and answer correctness are both checked deterministically
(substring/section match) rather than via another LLM-judge call, since the
gold answers were written around unambiguous facts (dollar thresholds, day
counts) precisely so this could be checked without spending more quota.
"""

import json
from pathlib import Path

from covenant.config import EVAL_DIR
from covenant.qa.generator import QAResult, answer_question
from covenant.qa.retriever import HybridRetriever
from covenant.llm import LLMClient

QA_GOLD_PATH = EVAL_DIR / "qa_gold.json"


def load_qa_gold(path: Path = QA_GOLD_PATH) -> list[dict]:
    return json.loads(path.read_text())


def _citation_is_correct(result: QAResult, expected_section: str | None) -> bool:
    if expected_section is None:
        return result.abstained
    if result.abstained:
        return False
    return any(c.section == expected_section for c in result.citations)


def _answer_is_correct(result: QAResult, expected_contains: list[str]) -> bool:
    if result.abstained:
        return False
    answer_lower = result.answer.lower()
    return all(token.lower() in answer_lower for token in expected_contains)


def run_qa_eval(
    *, retriever: HybridRetriever, client: LLMClient | None = None, gold_path: Path = QA_GOLD_PATH
) -> dict:
    client = client or LLMClient()
    gold = load_qa_gold(gold_path)

    citation_correct = 0
    answer_correct = 0
    abstention_correct = 0
    details = []

    for item in gold:
        result = answer_question(item["question"], retriever, client)

        cite_ok = _citation_is_correct(result, item["expected_section"])
        ans_ok = (
            result.abstained == item["should_abstain"]
            if item["should_abstain"]
            else _answer_is_correct(result, item["expected_answer_contains"])
        )
        abstain_ok = result.abstained == item["should_abstain"]

        citation_correct += int(cite_ok)
        answer_correct += int(ans_ok)
        abstention_correct += int(abstain_ok)

        details.append(
            {
                "id": item["id"],
                "question": item["question"],
                "abstained": result.abstained,
                "should_abstain": item["should_abstain"],
                "answer": result.answer,
                "citations": [f"{c.source} {c.section}" for c in result.citations],
                "citation_correct": cite_ok,
                "answer_correct": ans_ok,
            }
        )

    n = len(gold)
    return {
        "n": n,
        "metrics": {
            "citation_precision": {"target": 0.85, "result": round(citation_correct / n, 4)},
            "answer_correctness": {"target": 0.85, "result": round(answer_correct / n, 4)},
            "abstention_accuracy": {"target": 0.90, "result": round(abstention_correct / n, 4)},
        },
        "details": details,
    }
