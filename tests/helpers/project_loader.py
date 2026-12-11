# FROZEN — see tests/FROZEN_MANIFEST.sha256 — do not edit (Test Challenge Rule)
"""Build an a2rs.types.Project from tests/oracle/package/<case>/project.json (D-023 item 6)."""

from __future__ import annotations

import json
from pathlib import Path

from a2rs.types import ArrangementInput, Meta, Project

_ORACLE = Path(__file__).resolve().parent.parent / "oracle"


def load_project(case: str) -> Project:
    """project.json holds a2rs field names with repo-root-relative string paths."""
    case_dir = _ORACLE / "package" / case
    data = json.loads((case_dir / "project.json").read_text(encoding="utf-8"))

    def p(rel: str | None) -> Path | None:
        return Path(rel) if rel else None

    meta = Meta(
        artist=data["meta"]["artist"],
        title=data["meta"]["title"],
        album=data["meta"]["album"],
        year=data["meta"]["year"],
        dlc_key=data["meta"]["dlc_key"],
        art=p(data["meta"].get("art")),
        preview_start=data["meta"]["preview_start"],
        arrangement_name=data["meta"]["arrangement_name"],
        version=data["meta"]["version"],
        artist_sort=data["meta"]["artist_sort"],
        title_sort=data["meta"]["title_sort"],
        album_sort=data["meta"]["album_sort"],
        builder_version=data["meta"]["builder_version"],
        author=data["meta"]["author"],
        app_id=data["meta"]["app_id"],
    )
    arrangements = [
        ArrangementInput(
            xml=Path(a["xml"]),
            tone=Path(a["tone"]),
            persistent_id=a["persistent_id"],
            master_id=a["master_id"],
            route_mask=a["route_mask"],
            scroll_speed=a.get("scroll_speed", 1.3),
            priority=a.get("priority", 0),
            bass_picked=a.get("bass_picked", False),
            tuning_pitch=a.get("tuning_pitch", 440.0),
        )
        for a in data["arrangements"]
    ]
    return Project(
        meta=meta,
        arrangements=arrangements,
        wem_main=Path(data["wem_main"]),
        wem_preview=Path(data["wem_preview"]),
        volume_main=data["volume_main"],
        volume_preview=data["volume_preview"],
    )
