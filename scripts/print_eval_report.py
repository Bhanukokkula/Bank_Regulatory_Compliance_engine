"""Prints the Phase 3 extraction eval metric table. No LLM calls - reads the

materialized obligation DB and the hand-labeled gold set.
"""

from covenant.eval import run_extraction_eval


def main() -> None:
    result = run_extraction_eval()
    print(f"gold obligations:      {result['gold_count']}")
    print(f"predicted obligations: {result['predicted_count']}")
    print(f"matched pairs:         {result['matched_count']}")
    print()
    print(f"{'metric':<28} {'target':>8} {'result':>8}")
    for name, m in result["metrics"].items():
        print(f"{name:<28} {m['target']:>8.2f} {m['result']:>8.4f}")
    print()
    print(f"false negatives (missed gold obligations): {len(result['false_negatives'])}")
    print(f"false positives (unmatched predictions):    {len(result['false_positives'])}")


if __name__ == "__main__":
    main()
