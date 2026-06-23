import pytest

from covenant.ingestion import load_all_sections, load_section, segment_section
from covenant.ingestion.loader import FROZEN_SLICE


@pytest.mark.parametrize("section_id", list(FROZEN_SLICE))
def test_every_section_loads_and_is_nonempty(section_id):
    section = load_section(section_id)
    assert section.section_id == section_id
    assert len(section.raw_text) > 0


def test_load_section_rejects_unknown_id():
    with pytest.raises(ValueError):
        load_section("9999.999")


@pytest.mark.parametrize("section_id", list(FROZEN_SLICE))
def test_segments_round_trip_to_exact_source_offsets(section_id):
    section = load_section(section_id)
    segments = segment_section(section)
    assert len(segments) > 0
    for seg in segments:
        c = seg.citation
        assert section.raw_text[c.char_start : c.char_end] == seg.text
        assert seg.text == seg.text.strip()  # no stray leading/trailing whitespace
        assert c.section == section_id


@pytest.mark.parametrize("section_id", list(FROZEN_SLICE))
def test_segments_are_non_overlapping_and_ordered(section_id):
    section = load_section(section_id)
    segments = segment_section(section)
    for prev, nxt in zip(segments, segments[1:]):
        assert prev.citation.char_end <= nxt.citation.char_start


def test_segments_have_unique_ids_within_section():
    section = load_section("1020.220")
    segments = segment_section(section)
    ids = [s.id for s in segments]
    assert len(ids) == len(set(ids))


def test_load_all_sections_covers_full_frozen_slice():
    sections = load_all_sections()
    assert {s.section_id for s in sections} == set(FROZEN_SLICE)
