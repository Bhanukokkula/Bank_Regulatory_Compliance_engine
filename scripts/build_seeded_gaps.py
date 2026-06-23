"""Builds data/policy/seeded_gaps.json - the ground truth for Phase 6 gap eval.

These obligation IDs were deliberately left absent, contradicted, or only
partially covered when writing data/policy/internal_aml_policy.txt. This
script just validates the IDs exist in the obligation DB and writes the
ground-truth file; it makes no judgment calls itself.
"""

import json

from covenant.config import POLICY_DIR
from covenant.db import Store

ABSENT = (
    [f"OBL-1010.230-{i:03d}" for i in range(1, 15)]
    + ["OBL-1010.311-002"]
    + [f"OBL-1010.410-{i:03d}" for i in (26, 29, 30, 31, 32, 33)]
)
CONTRADICTORY = ["OBL-1010.311-001"]
PARTIAL = [
    f"OBL-1010.410-{i:03d}"
    for i in (8, 9, 10, 11, 12, 13, 14, 15, 17, 18, 19, 20, 21, 22, 23, 24, 25)
]

RATIONALES = {
    "OBL-1010.311-001": (
        "Policy section 4 states a $15,000 CTR threshold; the regulation "
        "requires reporting above $10,000. Direct numeric contradiction."
    ),
}

DEFAULT_RATIONALES = {
    "absent": "Policy never addresses this obligation's subject matter.",
    "partial": (
        "Policy section 6.2 gestures at wire transfer recordkeeping in general "
        "terms but does not address this obligation's specific requirement."
    ),
    "contradictory": "Policy states a requirement that conflicts with the regulation.",
}


def build() -> list[dict]:
    entries = []
    for obligation_id in ABSENT:
        entries.append(
            {
                "obligation_id": obligation_id,
                "gap_type": "absent",
                "severity": "high" if obligation_id.startswith("OBL-1010.230") else "medium",
                "rationale": RATIONALES.get(obligation_id, DEFAULT_RATIONALES["absent"]),
            }
        )
    for obligation_id in CONTRADICTORY:
        entries.append(
            {
                "obligation_id": obligation_id,
                "gap_type": "contradictory",
                "severity": "high",
                "rationale": RATIONALES.get(obligation_id, DEFAULT_RATIONALES["contradictory"]),
            }
        )
    for obligation_id in PARTIAL:
        entries.append(
            {
                "obligation_id": obligation_id,
                "gap_type": "partial",
                "severity": "medium",
                "rationale": RATIONALES.get(obligation_id, DEFAULT_RATIONALES["partial"]),
            }
        )
    return entries


def main() -> None:
    with Store() as store:
        known_ids = {o.id for o in store.list_obligations()}

    entries = build()
    missing = [e["obligation_id"] for e in entries if e["obligation_id"] not in known_ids]
    if missing:
        raise ValueError(f"seeded gap references unknown obligation IDs: {missing}")

    overlap = (
        set(ABSENT) & set(PARTIAL)
        | set(ABSENT) & set(CONTRADICTORY)
        | set(PARTIAL) & set(CONTRADICTORY)
    )
    if overlap:
        raise ValueError(f"obligation IDs assigned to more than one gap category: {overlap}")

    out_path = POLICY_DIR / "seeded_gaps.json"
    out_path.write_text(json.dumps(entries, indent=2))
    print(f"wrote {len(entries)} seeded gaps to {out_path}")
    print(f"  absent: {len(ABSENT)}, contradictory: {len(CONTRADICTORY)}, partial: {len(PARTIAL)}")


if __name__ == "__main__":
    main()
