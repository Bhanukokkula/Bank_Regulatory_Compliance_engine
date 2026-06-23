"""Phase 6: gap detection - derived entirely from already-persisted PolicyMapping

rows. No LLM call here; the LLM judgment already happened in Phase 5. This is
just a deterministic rule: any obligation mapped absent/partial/contradictory
is a gap, with severity assigned from coverage type + obligation modality.
"""

from covenant.db import Store
from covenant.schemas import Gap, Obligation, PolicyMapping

GAP_COVERAGE_TYPES = ("absent", "partial", "contradictory")


def _severity_for(obligation: Obligation, mapping: PolicyMapping) -> str:
    if mapping.coverage == "contradictory":
        return "high"
    if mapping.coverage == "absent":
        return "high" if obligation.modality in ("mandatory", "prohibited") else "medium"
    if mapping.coverage == "partial":
        return "medium"
    raise ValueError(f"not a gap coverage type: {mapping.coverage}")


def derive_gap(obligation: Obligation, mapping: PolicyMapping) -> Gap | None:
    if mapping.coverage not in GAP_COVERAGE_TYPES:
        return None
    return Gap(
        obligation_id=obligation.id,
        gap_type=mapping.coverage,
        severity=_severity_for(obligation, mapping),
        detail=mapping.rationale,
    )


def run_gap_detection(*, db_path=None) -> dict:
    store_kwargs = {"db_path": db_path} if db_path is not None else {}
    counts = {"high": 0, "medium": 0, "low": 0}
    with Store(**store_kwargs) as store:
        obligations = {o.id: o for o in store.list_obligations()}
        mappings = store.list_policy_mappings()

        gaps_written = 0
        for mapping in mappings:
            obligation = obligations.get(mapping.obligation_id)
            if obligation is None:
                continue
            gap = derive_gap(obligation, mapping)
            if gap is not None:
                store.upsert_gap(gap)
                counts[gap.severity] += 1
                gaps_written += 1

    return {"gaps_written": gaps_written, "by_severity": counts}
