# FROZEN — see tests/FROZEN_MANIFEST.sha256 — do not edit (Test Challenge Rule)
"""PSARC entry reader (D-023 item 1). Vendored PSARC is imported lazily."""

from __future__ import annotations

from pathlib import Path


def read_entry(psarc: Path, name: str) -> bytes:
    """Decrypt/decompress one entry from a PSARC file."""
    from a2rs._vendor.rocksmith.psarc import PSARC  # lazy: not vendored until S-020

    arc = PSARC(str(psarc))
    return arc.read(name) if hasattr(arc, "read") else arc.extract(name)
