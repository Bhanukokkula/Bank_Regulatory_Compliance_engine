"""Deterministic clause-level segmentation of a regulation section.

Splits a section's raw text into line-level segments (the eCFR full-text dump
already puts one paragraph/clause per line) and assigns each one a stable
Citation with exact char offsets into the section's raw text. No LLM.
"""

import re

from pydantic import BaseModel

from covenant.ingestion.loader import RegulationSection
from covenant.schemas import Citation

# Matches a leading paragraph marker chain at the start of a line, e.g.
# "(a)", "(1)", "(i)", "(A)", or chained "(a)(1)(i)".
_MARKER_RE = re.compile(r"^(\([a-zA-Z0-9]+\))+")


class Segment(BaseModel):
    """One clause-level unit of a regulation section, addressable by citation."""

    id: str
    citation: Citation
    text: str


def _extract_marker(line: str) -> str | None:
    match = _MARKER_RE.match(line.strip())
    return match.group(0) if match else None


def segment_section(section: RegulationSection) -> list[Segment]:
    text = section.raw_text
    segments: list[Segment] = []
    cursor = 0
    seg_index = 0
    for line in text.split("\n"):
        line_start = cursor
        line_end = cursor + len(line)
        cursor = line_end + 1  # account for the '\n' consumed by split

        stripped = line.strip()
        if not stripped:
            continue

        # char_start/char_end bound the line's content exactly as it appears
        # in section.raw_text (leading/trailing whitespace on the line excluded).
        lstrip_offset = len(line) - len(line.lstrip())
        rstrip_offset = len(line) - len(line.rstrip())
        char_start = line_start + lstrip_offset
        char_end = line_end - rstrip_offset

        marker = _extract_marker(stripped)
        seg_index += 1
        segments.append(
            Segment(
                id=f"SEG-{section.section_id}-{seg_index:03d}",
                citation=Citation(
                    source=section.source,
                    section=section.section_id,
                    subsection=marker,
                    char_start=char_start,
                    char_end=char_end,
                ),
                text=text[char_start:char_end],
            )
        )
    return segments
