# FROZEN — see tests/FROZEN_MANIFEST.sha256 — do not edit (Test Challenge Rule)
"""SNG container section comparison (D-023 item 1; T-067). Vendored Song is imported lazily."""

from __future__ import annotations


def compare_sections(a: bytes, b: bytes, sections: list[str]) -> list[str]:
    """Parse both SNGs and compare the named sections; return mismatch descriptions.

    sections = the keys of the vendored Song container in struct order (R-321);
    per-level arrays (notes, anchors, fingerprints, ...) are compared inside each
    level section.
    """
    from a2rs._vendor.rocksmith.sng import Song  # lazy: not vendored until S-020

    sa = Song.parse(a)
    sb = Song.parse(b)
    mismatches: list[str] = []
    for section in sections:
        va = _section(sa, section)
        vb = _section(sb, section)
        if not _equal(va, vb):
            mismatches.append(f"section {section!r} differs")
    return mismatches


def _section(container, name: str):
    try:
        if isinstance(container, dict):
            return container[name]
        return getattr(container, name)
    except (KeyError, AttributeError):
        return "<missing>"


def _equal(a, b) -> bool:
    if type(a) is not type(b):
        return False
    if isinstance(a, (list, tuple)):
        return len(a) == len(b) and all(_equal(x, y) for x, y in zip(a, b))
    if hasattr(a, "__dict__") and not isinstance(a, (bytes, str)):
        return _equal(vars(a), vars(b))
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(_equal(a[k], b[k]) for k in a)
    return a == b
