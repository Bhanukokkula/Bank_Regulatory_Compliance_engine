"""One-time script: extract plain text for the frozen CFR slice from the eCFR
full-text XML dumps in data/regulation/_part_*.xml, and write one .txt per
section under data/regulation/sections/.

This is deterministic text extraction from a downloaded government source.
No LLM involved. Re-run only if the frozen slice changes.
"""

import re
import xml.etree.ElementTree as ET
from pathlib import Path

REG_DIR = Path(__file__).resolve().parents[1] / "data" / "regulation"
OUT_DIR = REG_DIR / "sections"

TARGET_SECTIONS = {
    "1010.230": REG_DIR / "_part_1010.xml",
    "1010.311": REG_DIR / "_part_1010.xml",
    "1010.410": REG_DIR / "_part_1010.xml",
    "1020.210": REG_DIR / "_part_1020.xml",
    "1020.220": REG_DIR / "_part_1020.xml",
    "1020.310": REG_DIR / "_part_1020.xml",
    "1020.311": REG_DIR / "_part_1020.xml",
    "1020.312": REG_DIR / "_part_1020.xml",
    "1020.313": REG_DIR / "_part_1020.xml",
    "1020.320": REG_DIR / "_part_1020.xml",
}


def _clean_text(text: str) -> str:
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r" *\n *", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def extract_section_text(xml_path: Path, section_id: str) -> str:
    tree = ET.parse(xml_path)
    root = tree.getroot()
    for div in root.iter("DIV8"):
        if div.get("N") == section_id:
            text = "".join(div.itertext())
            return _clean_text(text)
    raise ValueError(f"section {section_id} not found in {xml_path}")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for section_id, xml_path in TARGET_SECTIONS.items():
        text = extract_section_text(xml_path, section_id)
        out_path = OUT_DIR / f"{section_id}.txt"
        out_path.write_text(text + "\n")
        print(f"wrote {out_path} ({len(text)} chars)")


if __name__ == "__main__":
    main()
