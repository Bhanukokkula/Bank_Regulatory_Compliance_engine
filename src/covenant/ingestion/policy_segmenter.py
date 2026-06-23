"""Deterministic paragraph/sentence segmentation of the internal policy doc.

The policy is prose (not the eCFR's one-clause-per-line layout), so it is
segmented by blank-line-delimited paragraphs, then by sentence within each
paragraph that looks like body text (short header-style lines are kept
whole). Every segment's char offsets are exact into the document's raw
text - same round-trip guarantee as the regulation segmenter. No LLM.
"""

import re

from pydantic import BaseModel

from covenant.ingestion.policy_loader import PolicyDocument
from covenant.schemas.policy_mapping import PolicySpan

# Sentence boundary: terminal punctuation preceded by a real word (3+ letters,
# so numbered headers like "1." and abbreviations like "No." don't trigger a
# split), followed by whitespace and a capital/digit/quote starting the next
# sentence.
_SENTENCE_SPLIT_RE = re.compile(r"(?<=[a-zA-Z]{3}[.!?])\s+(?=[A-Z0-9\"\(])")


class PolicySegment(BaseModel):
    """One addressable unit of the internal policy document."""

    id: str
    span: PolicySpan


def _split_sentences(paragraph: str) -> list[str]:
    # Headers/short lines with no sentence-ending punctuation stay whole.
    if not _SENTENCE_SPLIT_RE.search(paragraph) and len(paragraph) < 120:
        return [paragraph]
    parts = [s for s in _SENTENCE_SPLIT_RE.split(paragraph) if s.strip()]
    return parts or [paragraph]


def segment_policy(document: PolicyDocument) -> list[PolicySegment]:
    text = document.raw_text
    segments: list[PolicySegment] = []
    seg_index = 0
    cursor = 0

    for para in text.split("\n\n"):
        para_start = text.index(para, cursor)
        cursor = para_start + len(para)

        stripped = para.strip()
        if not stripped:
            continue

        local_cursor = 0
        for sentence in _split_sentences(stripped):
            sentence = sentence.strip()
            if not sentence:
                continue
            local_idx = para.index(sentence, local_cursor)
            local_cursor = local_idx + 1
            char_start = para_start + local_idx
            char_end = char_start + len(sentence)

            seg_index += 1
            segments.append(
                PolicySegment(
                    id=f"PSEG-{document.doc_id}-{seg_index:03d}",
                    span=PolicySpan(
                        doc_id=document.doc_id,
                        char_start=char_start,
                        char_end=char_end,
                        text=text[char_start:char_end],
                    ),
                )
            )
    return segments
