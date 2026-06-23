"""Phase 2: LLM obligation extraction -> typed Obligation rows in SQLite.

The LLM only proposes obligations + their verbatim text. Char offsets are
never trusted from the model - we locate `verbatim_text` in the section's
raw text ourselves, so every persisted Citation is exact and inspectable
with zero LLM involvement at read time.
"""

import json
import re
from pathlib import Path

from covenant.config import (
    ARTIFACTS_DIR,
    EXTRACTION_WARNINGS_PATH,
    OBLIGATIONS_JSON_PATH,
)
from covenant.db import Store
from covenant.extraction.guidelines import OBLIGATION_DEFINITION
from covenant.extraction.llm_schema import ExtractedObligationList
from covenant.ingestion import RegulationSection, load_all_sections
from covenant.llm import LLMClient
from covenant.schemas import Citation, Obligation

SYSTEM_PROMPT = (
    "You are a regulatory analyst extracting discrete legal obligations from "
    "U.S. financial regulation text (31 CFR / BSA-AML rules). Follow the "
    "extraction rules exactly. Output must be valid JSON matching the given "
    "schema. Never invent text that is not in the source - every "
    "verbatim_text value must be copied character-for-character from the "
    "provided section text."
)


def _build_prompt(section: RegulationSection) -> str:
    return (
        f"{OBLIGATION_DEFINITION}\n\n"
        f"SOURCE: 31 CFR {section.section_id}\n"
        f"SECTION TEXT (extract obligations only from this text):\n"
        f"---\n{section.raw_text}\n---\n\n"
        "Return every obligation found in the section text above as a JSON "
        'object: {"obligations": [...]}, following the schema.'
    )


def _all_exact_spans(raw_text: str, verbatim_text: str) -> list[tuple[int, int]]:
    spans = []
    start = 0
    while True:
        idx = raw_text.find(verbatim_text, start)
        if idx == -1:
            break
        spans.append((idx, idx + len(verbatim_text)))
        start = idx + 1
    return spans


def _all_fuzzy_spans(raw_text: str, verbatim_text: str) -> list[tuple[int, int]]:
    """Whitespace-insensitive fallback for when the model normalized whitespace."""
    normalized_pattern = re.escape(verbatim_text.strip())
    normalized_pattern = re.sub(r"(\\\s)+|\s+", r"\\s+", normalized_pattern)
    return [(m.start(), m.end()) for m in re.finditer(normalized_pattern, raw_text)]


def _locate_span(
    raw_text: str, verbatim_text: str, occurrence_index: int
) -> tuple[int, int] | None:
    """Find the char span of the `occurrence_index`-th (0-based) occurrence of

    `verbatim_text` inside `raw_text`, in document order. Tracking occurrence
    index (rather than always taking the first match) matters because the CFR
    text genuinely repeats near-identical clauses for different bank
    categories (e.g. §1020.210(a) vs (b)) - each occurrence is a distinct
    obligation and must get its own citation span.
    """
    spans = _all_exact_spans(raw_text, verbatim_text)
    if not spans:
        spans = _all_fuzzy_spans(raw_text, verbatim_text)
    if not spans:
        return None
    if occurrence_index < len(spans):
        return spans[occurrence_index]
    return spans[-1]  # more LLM-reported occurrences than found; clamp to last


def extract_obligations_for_section(
    section: RegulationSection, client: LLMClient
) -> tuple[list[Obligation], list[dict]]:
    """Returns (obligations, warnings) for one section. Raises QuotaExceededError

    unmodified if the LLM call hits a quota/rate-limit error - the caller must
    let that propagate and stop the run.
    """
    prompt = _build_prompt(section)
    raw_json = client.generate(
        prompt, system=SYSTEM_PROMPT, response_schema=ExtractedObligationList
    )

    parsed = ExtractedObligationList.model_validate_json(raw_json)

    obligations: list[Obligation] = []
    warnings: list[dict] = []
    seen_counts: dict[str, int] = {}
    for i, item in enumerate(parsed.obligations, start=1):
        occurrence_index = seen_counts.get(item.verbatim_text, 0)
        seen_counts[item.verbatim_text] = occurrence_index + 1

        span = _locate_span(section.raw_text, item.verbatim_text, occurrence_index)
        if span is None:
            warnings.append(
                {
                    "section": section.section_id,
                    "issue": "verbatim_text not found in source",
                    "verbatim_text": item.verbatim_text,
                    "action": item.action,
                }
            )
            continue

        char_start, char_end = span
        total_occurrences = len(_all_exact_spans(section.raw_text, item.verbatim_text))
        if total_occurrences > 1:
            warnings.append(
                {
                    "section": section.section_id,
                    "issue": (
                        f"verbatim_text occurs {total_occurrences}x in source; "
                        f"used occurrence #{occurrence_index + 1} in document order"
                    ),
                    "verbatim_text": item.verbatim_text,
                }
            )

        obligation_id = f"OBL-{section.section_id}-{i:03d}"
        obligations.append(
            Obligation(
                id=obligation_id,
                citation=Citation(
                    source=section.source,
                    section=section.section_id,
                    subsection=None,
                    char_start=char_start,
                    char_end=char_end,
                ),
                verbatim_text=section.raw_text[char_start:char_end],
                actor=item.actor,
                modality=item.modality,
                trigger=item.trigger,
                action=item.action,
                deadline=item.deadline,
                obligation_type=item.obligation_type,
                normalized_statement=item.normalized_statement,
            )
        )
    return obligations, warnings


def run_extraction(
    *,
    db_path: Path | None = None,
    client: LLMClient | None = None,
    artifacts_dir: Path = ARTIFACTS_DIR,
) -> dict:
    """Runs extraction over the full frozen slice and persists results to SQLite

    + JSON mirror. Returns a summary dict. Propagates QuotaExceededError
    unmodified on any quota/rate-limit error - stop and report, no retry.
    """
    client = client or LLMClient()
    artifacts_dir.mkdir(parents=True, exist_ok=True)

    all_warnings: list[dict] = []
    store_kwargs = {"db_path": db_path} if db_path is not None else {}
    with Store(**store_kwargs) as store:
        for section in load_all_sections():
            obligations, warnings = extract_obligations_for_section(section, client)
            for ob in obligations:
                store.upsert_obligation(ob)
            all_warnings.extend(warnings)

        store.mirror_to_json(OBLIGATIONS_JSON_PATH)
        count = store.count_obligations()

    EXTRACTION_WARNINGS_PATH.write_text(json.dumps(all_warnings, indent=2))

    return {
        "obligation_count": count,
        "warning_count": len(all_warnings),
        "warnings_path": str(EXTRACTION_WARNINGS_PATH),
        "obligations_json_path": str(OBLIGATIONS_JSON_PATH),
    }
