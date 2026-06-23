"""Builds eval/gold_obligations.json from hand-labeled entries below.

Each entry gives verbatim_text (must be an exact substring of the section's
raw text - script fails loudly if not) plus the other Obligation fields.
Char offsets are resolved automatically using the same occurrence-aware
matching logic as the extraction pipeline, so duplicate text in the source
(e.g. repeated clauses for two bank categories) resolves to sequential
occurrences in document order - entries must be listed in document order
per section for this to work.
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from covenant.extraction.extractor import _locate_span
from covenant.ingestion import load_section
from covenant.schemas import Citation, Obligation
from gold_entries import GOLD_ENTRIES


def build() -> list[dict]:
    obligations = []
    by_section: dict[str, list[dict]] = {}
    for entry in GOLD_ENTRIES:
        by_section.setdefault(entry["section"], []).append(entry)

    for section_id, entries in by_section.items():
        section = load_section(section_id)
        seen_counts: dict[str, int] = {}
        for i, entry in enumerate(entries, start=1):
            text = entry["verbatim_text"]
            occurrence_index = seen_counts.get(text, 0)
            seen_counts[text] = occurrence_index + 1

            span = _locate_span(section.raw_text, text, occurrence_index)
            if span is None:
                raise ValueError(
                    f"GOLD TRANSCRIPTION ERROR in {section_id} entry #{i}: "
                    f"verbatim_text not found in source:\n{text!r}"
                )
            char_start, char_end = span
            actual = section.raw_text[char_start:char_end]
            if actual != text:
                raise ValueError(
                    f"GOLD SPAN MISMATCH in {section_id} entry #{i}: "
                    f"expected {text!r}, got {actual!r}"
                )

            obligation_id = f"GOLD-{section_id}-{i:03d}"
            ob = Obligation(
                id=obligation_id,
                citation=Citation(
                    source=section.source,
                    section=section_id,
                    subsection=None,
                    char_start=char_start,
                    char_end=char_end,
                ),
                verbatim_text=text,
                actor=entry["actor"],
                modality=entry["modality"],
                trigger=entry.get("trigger"),
                action=entry["action"],
                deadline=entry.get("deadline"),
                obligation_type=entry["obligation_type"],
                normalized_statement=entry["normalized_statement"],
            )
            obligations.append(ob.model_dump())

    return obligations


if __name__ == "__main__":
    obligations = build()
    out_path = Path(__file__).resolve().parent / "gold_obligations.json"
    with open(out_path, "w") as f:
        json.dump(obligations, f, indent=2)
    print(f"wrote {len(obligations)} gold obligations to {out_path}")
    from collections import Counter

    print("by section:", Counter(o["citation"]["section"] for o in obligations))
