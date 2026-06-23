"""Loads the synthetic internal AML policy from data/policy/.

Deterministic, no LLM. Mirrors covenant.ingestion.loader for the regulation
side, but the policy is a single document rather than a slice of sections.
"""

from dataclasses import dataclass
from pathlib import Path

from covenant.config import POLICY_DIR

POLICY_DOC_ID = "internal_aml_policy"
POLICY_FILE = POLICY_DIR / "internal_aml_policy.txt"


@dataclass(frozen=True)
class PolicyDocument:
    doc_id: str
    raw_text: str  # exact text; every PolicySpan offset is into this string


def load_policy(path: Path = POLICY_FILE) -> PolicyDocument:
    return PolicyDocument(doc_id=POLICY_DOC_ID, raw_text=path.read_text())
