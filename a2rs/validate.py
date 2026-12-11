"""a2rs.validate — interface stub (D-002). Implemented in S-017."""

from __future__ import annotations

import xml.etree.ElementTree as ET

from .types import Issue


def check(xml: ET.Element, max_fret: int = 22, capo: int = 0, dlc_key: str | None = None) -> list[Issue]:
    """D-018; E004 uses max_fret/capo, E013 uses dlc_key (skipped when None)."""
    raise NotImplementedError
