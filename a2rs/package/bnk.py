"""a2rs.package.bnk — interface stub (D-002). Implemented in S-020 (port of SoundBank.fs)."""

from __future__ import annotations

from ..types import BnkIds, Project


def write(project: Project, ids: BnkIds, which: str) -> bytes:
    """which: "main" | "preview"; T-066 compares against the oracle BNK byte-for-byte."""
    raise NotImplementedError
