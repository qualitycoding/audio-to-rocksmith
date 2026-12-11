"""a2rs.verify — interface stub (D-002). Implemented in S-024."""

from __future__ import annotations

from pathlib import Path

from .types import VerifyReport


def run(psarc: Path, xml: Path | None) -> VerifyReport:
    """checks toc/entries/sng_counts/lengths/note_times/banks/key (D-026 item 7, D-025 item 15)."""
    raise NotImplementedError
