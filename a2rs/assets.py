"""a2rs.assets — runtime asset resolution (D-028 item 3).

Runtime assets (the rsenumerable flats and the four Wwise MIT template zips)
are fetched by ``a2rs fetch-assets`` into ``A2RS_ASSET_DIR`` (default: the
platform user data dir); they are never committed.  ``path(name)`` resolves an
asset and raises ``InputError`` (exit 2) with an actionable message when it is
missing.
"""

from __future__ import annotations

import os
from pathlib import Path

from a2rs.errors import InputError


def asset_dir() -> Path:
    override = os.environ.get("A2RS_ASSET_DIR")
    if override:
        return Path(override)
    try:
        import platformdirs

        return Path(platformdirs.user_data_dir("a2rs")) / "assets"
    except ImportError:
        return Path.home() / ".local" / "share" / "a2rs" / "assets"


def path(name: str) -> Path:
    target = asset_dir() / name
    if not target.is_file():
        raise InputError(
            f"runtime asset '{name}' not found in {asset_dir()} — run `a2rs fetch-assets`"
        )
    return target
