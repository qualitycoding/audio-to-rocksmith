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
    return Song.parse(Song.build(song))
