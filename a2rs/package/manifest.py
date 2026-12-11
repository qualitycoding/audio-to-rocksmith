"""a2rs.package.manifest — interface stub (D-002). Implemented in S-020."""

from __future__ import annotations

from ..types import ArrangementInput, Project


def create(project: Project, arr: ArrangementInput) -> dict:
    """-> per-arrangement manifest JSON (D-010, D-023 item 7)."""
    raise NotImplementedError
