"""a2rs.package.showlights — interface stub (D-002). Implemented in S-020."""

from __future__ import annotations

from pathlib import Path


def create(xml: Path, seed: int) -> str:
    """seed = RunArgs.seed (default 0); fog notes random, beat-derived structure deterministic (D-028 item 18)."""
    raise NotImplementedError
