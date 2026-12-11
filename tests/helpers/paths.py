# FROZEN — see tests/FROZEN_MANIFEST.sha256 — do not edit (Test Challenge Rule)
"""Resolve fixture logical names via tests/fixtures/rsnet/PATHS.md (D-024 item 15)."""

from __future__ import annotations

from pathlib import Path

_RSNET = Path(__file__).resolve().parent.parent / "fixtures" / "rsnet"
_PATHS_MD = _RSNET / "PATHS.md"

_table: dict[str, Path] | None = None


def _load() -> dict[str, Path]:
    global _table
    if _table is None:
        table: dict[str, Path] = {}
        for line in _PATHS_MD.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not (line.startswith("|") and line.endswith("|")):
                continue
            cells = [c.strip() for c in line.strip("|").split("|")]
            if len(cells) != 2 or cells[0] in ("logical", "---") or cells[0].startswith("-"):
                continue
            logical, rel = cells
            if rel.startswith("---"):
                continue
            table[logical.strip("`")] = _RSNET / rel.strip("`")
        _table = table
    return _table


def resolve(logical: str) -> Path:
    """Repo-relative fixture path for a logical name from PATHS.md."""
    return _load()[logical]


def all_paths() -> dict[str, Path]:
    return dict(_load())
