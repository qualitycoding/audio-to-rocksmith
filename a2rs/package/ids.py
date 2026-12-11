"""a2rs.package.ids — interface stub (D-002, D-010a). Implemented in S-022."""

from __future__ import annotations

from pathlib import Path

from ..types import BnkIds


def load_or_draw(work_dir: Path, dlc_key: str, new_ids: bool = False) -> tuple[BnkIds, str, int]:
    """ids.json reuse/draw (D-010a, D-027 item 11); returns (ids, persistent_id, master_id)."""
    raise NotImplementedError
