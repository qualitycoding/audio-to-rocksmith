"""a2rs.package.build — interface stub (D-002). Implemented in S-020/S-025."""

from __future__ import annotations

from pathlib import Path

from ..types import BnkIds, Project


def build(project: Project, out_dir: Path, ids: BnkIds | None = None) -> Path:
    """D-010; ids=None draws fresh and never reuses (D-028 item 18)."""
    raise NotImplementedError
