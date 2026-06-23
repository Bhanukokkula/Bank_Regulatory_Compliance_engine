"""Prints the Phase 6 gap detection eval report. No LLM calls - reads the

materialized PolicyMapping/Gap rows and the seeded ground truth.
"""

from covenant.gaps import run_gap_eval


def main() -> None:
    result = run_gap_eval()
    print(f"obligations:            {result['obligation_count']}")
    print(f"ground-truth covered:    {result['ground_truth_covered_count']}")
    print(f"seeded gaps:             {result['seeded_gap_count']}")
    print()
    print(f"{'metric':<26} {'target':>8} {'result':>8}")
    for name, m in result["metrics"].items():
        print(f"{name:<26} {m['target']:>8.2f} {m['result']:>8.4f}")
    print()
    print("confusion matrix (rows=ground truth, cols=predicted):")
    labels = ("covered", "partial", "absent", "contradictory")
    print(f"{'':<16}" + "".join(f"{label:>14}" for label in labels))
    for truth in labels:
        row = result["confusion_matrix"][truth]
        print(f"{truth:<16}" + "".join(f"{row[label]:>14}" for label in labels))
    print()
    print(
        f"false positive gaps (seeded covered, flagged as gap): {len(result['false_positive_gaps'])}"
    )
    print(
        f"false negative gaps (seeded gap, missed):              {len(result['false_negative_gaps'])}"
    )


if __name__ == "__main__":
    main()
