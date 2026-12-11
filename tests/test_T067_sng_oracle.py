# FROZEN — see tests/FROZEN_MANIFEST.sha256 — do not edit (Test Challenge Rule)
"""T-067: for every case in ORACLE_MANIFEST.sha256 (8 SNG cases incl. fix_ms),
sng.from_xml(xml) equals Song.parse(oracle.sng) field-for-field except the D-016
exclusions (metadata.lastConversionDateTime, Note.hash); Note.hash unique per level;
per-section comparison via tests.helpers.sng.compare_sections; time strings with 4+
decimals are truncated.

Req: D-016.
"""

import hashlib
import re
from pathlib import Path

import pytest

from a2rs.sng import from_xml
from tests.helpers import sng as sng_helper

ORACLE = Path(__file__).parent / "oracle"


def _cases() -> list[str]:
    cases = []
    for line in (ORACLE / "ORACLE_MANIFEST.sha256").read_text().splitlines():
        m = re.match(r"\S+\s+sng/(\w+)\.sng$", line.strip())
        if m:
            cases.append(m.group(1))
    return sorted(set(cases))


def test_T067_manifest_lists_eight_cases_incl_fix_ms():
    cases = _cases()
    assert len(cases) == 8
    assert "fix_ms" in cases


@pytest.mark.parametrize("case", _cases())
def test_T067_sng_matches_oracle(case: str):
    from a2rs._vendor.rocksmith.sng import Song

    xml = __import__("xml.etree.ElementTree", fromlist=["parse"]).parse(ORACLE / "xml" / f"{case}.xml").getroot()
    converted = from_xml(xml)
    oracle = Song.parse((ORACLE / "sng" / f"{case}.sng").read_bytes())

    container = converted if isinstance(converted, dict) else vars(converted)
    sections = list(container.keys())
    mismatches = sng_helper.compare_sections(
        (ORACLE / "sng" / f"{case}.sng").read_bytes(),
        Song.build(converted),
        [s for s in sections if s not in ("metadata",)],
    )
    assert mismatches == [], (case, mismatches)

    # metadata: all fields except lastConversionDateTime
    def meta_of(c):
        m = c["metadata"] if isinstance(c, dict) else c.metadata
        d = dict(m) if isinstance(m, dict) else {k: v for k, v in vars(m).items() if not k.startswith("_")}
        d.pop("lastConversionDateTime", None)
        return d

    assert meta_of(converted) == meta_of(oracle)

    # Note.hash unique per level
    for level in (converted["levels"] if isinstance(converted, dict) else converted.levels):
        notes = level["notes"] if isinstance(level, dict) else level.notes
        hashes = [(n["hash"] if isinstance(n, dict) else n.hash) for n in notes]
        assert len(hashes) == len(set(hashes))
