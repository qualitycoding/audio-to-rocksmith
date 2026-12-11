"""a2rs.meta — interface stub (D-002). Implemented in S-011."""

from __future__ import annotations


def sanitise(s: str) -> str:
    """D-023 item 22: strip path separators and control characters, collapse ".."."""
    raise NotImplementedError


def dlc_key(artist: str, title: str, audio_sha256: str, override: str | None = None) -> str:
    """D-010a / D-028 item 22: A2R + 5 + 5 + 8 hex; raises InputError."""
    raise NotImplementedError
