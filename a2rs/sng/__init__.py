"""a2rs.sng — XML -> SNG conversion (S-021, D-016).

Python port of Rocksmith2014.NET ``ConvertInstrumental.xmlToSng`` producing a
construct Container equal to ``Song.parse(oracle.sng)`` field-for-field except
the D-016 exclusions (``metadata.lastConversionDateTime``, volatile fields).
"""

from __future__ import annotations

import xml.etree.ElementTree as ET

from .convert import xml_to_sng
from .reader import read_arrangement


def from_xml(xml: ET.Element):
    """(xml: ET.Element) -> construct Container (D-016); equals the oracle SNG
    field-for-field except D-016 exclusions."""
    from a2rs._vendor.rocksmith.sng import Song

    arrangement = read_arrangement(xml)
    song = xml_to_sng(arrangement)
    container = Song.parse(Song.build(song))
    # The vendored 0x0L Level struct predates the per-level chords array the F#
    # format carries (XmlToSngLevel), so Song.build drops it; re-attach the
    # converted chords for callers that read them (T-062). Packing is unaffected:
    # the construct ignores the extra key on build.
    for lvl, src in zip(container["levels"], song["levels"]):
        lvl["chords"] = src["chords"]
    return container
