"""Phase 5: policy <-> obligation mapping.

For each obligation: retrieve candidate policy spans by embedding similarity
(no LLM), then ask Gemini to classify coverage (covered/partial/absent/
contradictory) and pick which candidates are evidence by index - never by
re-quoting text - so every persisted PolicySpan has exact, pre-computed
char offsets into the policy document.
"""

from covenant.db import Store
from covenant.ingestion import load_policy, segment_policy
from covenant.llm import LLMClient
from covenant.mapping.llm_schema import MappingClassification
from covenant.mapping.retriever import PolicyRetriever, RetrievedSpan
from covenant.schemas import Obligation, PolicyMapping, PolicySpan

SYSTEM_PROMPT = (
    "You are a regulatory compliance analyst comparing a bank's internal "
    "policy against a specific legal obligation. You are given the "
    "obligation and a numbered list of candidate excerpts from the bank's "
    "policy (retrieved by semantic similarity - not all of them may be "
    "relevant). Decide whether the policy covers the obligation: "
    "'covered' (the policy fully addresses this duty), 'partial' (the "
    "policy addresses it but misses a material element - e.g. a specific "
    "deadline, threshold, or sub-requirement), 'absent' (the policy never "
    "addresses this duty), or 'contradictory' (the policy states something "
    "that conflicts with the obligation, e.g. a different numeric "
    "threshold). Cite evidence ONLY by the index numbers of the candidate "
    "excerpts given - do not invent or quote text yourself."
)


def _build_prompt(obligation: Obligation, candidates: list[RetrievedSpan]) -> str:
    candidate_lines = "\n".join(
        f"[{i + 1}] {c.segment.span.text}" for i, c in enumerate(candidates)
    )
    return (
        f"OBLIGATION:\n"
        f"Actor: {obligation.actor}\n"
        f"Modality: {obligation.modality}\n"
        f"Action: {obligation.action}\n"
        f"Trigger: {obligation.trigger or 'none'}\n"
        f"Deadline: {obligation.deadline or 'none'}\n"
        f"Normalized statement: {obligation.normalized_statement}\n"
        f"Source text: {obligation.verbatim_text}\n\n"
        f"CANDIDATE POLICY EXCERPTS:\n{candidate_lines}\n\n"
        "Classify coverage and return evidence_indices as a list of the "
        "candidate numbers (1-based) that support your judgment. If no "
        "candidate is relevant, return coverage='absent' and "
        "evidence_indices=[]."
    )


def map_obligation(
    obligation: Obligation, retriever: PolicyRetriever, client: LLMClient, *, k: int = 6
) -> PolicyMapping:
    candidates = retriever.retrieve(obligation.normalized_statement, k=k)
    prompt = _build_prompt(obligation, candidates)
    raw_json = client.generate(prompt, system=SYSTEM_PROMPT, response_schema=MappingClassification)
    parsed = MappingClassification.model_validate_json(raw_json)

    evidence: list[PolicySpan] = []
    for idx in parsed.evidence_indices:
        if 1 <= idx <= len(candidates):
            evidence.append(candidates[idx - 1].segment.span)

    confidence = min(1.0, max(0.0, parsed.confidence))
    return PolicyMapping(
        obligation_id=obligation.id,
        coverage=parsed.coverage,
        policy_evidence=evidence,
        confidence=confidence,
        rationale=parsed.rationale,
    )


def run_mapping(*, db_path=None, client: LLMClient | None = None, k: int = 6) -> dict:
    """Runs mapping for every persisted obligation. Propagates

    QuotaExceededError unmodified on any quota/rate-limit error - stop and
    report, no retry.
    """
    client = client or LLMClient()
    policy_doc = load_policy()
    segments = segment_policy(policy_doc)
    retriever = PolicyRetriever(segments)

    store_kwargs = {"db_path": db_path} if db_path is not None else {}
    coverage_counts: dict[str, int] = {}
    with Store(**store_kwargs) as store:
        obligations = store.list_obligations()
        for obligation in obligations:
            mapping = map_obligation(obligation, retriever, client, k=k)
            store.upsert_policy_mapping(mapping)
            coverage_counts[mapping.coverage] = coverage_counts.get(mapping.coverage, 0) + 1

    return {
        "obligation_count": len(obligations),
        "coverage_counts": coverage_counts,
    }
