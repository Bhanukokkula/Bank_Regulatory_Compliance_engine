"""Loads the frozen CFR slice from data/regulation/sections/*.txt.

Deterministic, no LLM. The raw text loaded here is the single source of truth
that every Citation char_start/char_end offset is measured against.
"""

from dataclasses import dataclass

from covenant.config import REGULATION_DIR

SECTIONS_DIR = REGULATION_DIR / "sections"

# The frozen slice (section id -> human label), per SPEC.md section 4.1.
FROZEN_SLICE = {
    "1020.210": "AML program requirements for banks",
    "1020.220": "Customer Identification Program (CIP)",
    "1010.230": "Beneficial ownership / customer due diligence",
    "1020.320": "Suspicious Activity Reports (SAR)",
    "1010.311": "Currency Transaction Report (CTR) filing obligation",
    "1020.310": "CTR cross-reference for banks",
    "1020.311": "CTR exemptions cross-reference for banks",
    "1020.312": "CTR identification cross-reference for banks",
    "1020.313": "CTR aggregation cross-reference for banks",
    "1010.410": "Recordkeeping / funds-transfer (Travel Rule)",
}


@dataclass(frozen=True)
class RegulationSection:
    section_id: str
    source: str  # e.g. "31 CFR 1020.220"
    raw_text: str  # exact text; every Citation offset is into this string


def load_section(section_id: str) -> RegulationSection:
    if section_id not in FROZEN_SLICE:
        raise ValueError(f"{section_id} is not part of the frozen slice")
    path = SECTIONS_DIR / f"{section_id}.txt"
    raw_text = path.read_text()
    return RegulationSection(section_id=section_id, source="31 CFR", raw_text=raw_text)


def load_all_sections() -> list[RegulationSection]:
    return [load_section(sid) for sid in FROZEN_SLICE]
