#!/usr/bin/env python3
"""Write a2rs/_build_info.json (git-ignored; D-028 item 24).

Records the probed inference backend, the SHA-256 of the current OS's
requirement lock, and platform/python versions. Called in CI and before
`uv build`.
"""

from __future__ import annotations

import hashlib
import json
import platform
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))

LOCK_BY_PLATFORM = {
    "Linux": "requirements-linux.lock",
    "Windows": "requirements-win.lock",
    "Darwin": "requirements-mac.lock",
}


def lock_sha256() -> str | None:
    name = LOCK_BY_PLATFORM.get(platform.system())
    if name is None:
        return None
    path = REPO_ROOT / name
    if not path.exists():
        return None
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    from a2rs._backend import probe

    info = {
        "backend": probe(),
        "lock_sha256": lock_sha256(),
        "lock": LOCK_BY_PLATFORM.get(platform.system()),
        "python": platform.python_version(),
        "platform": platform.platform(),
        "implementation": platform.python_implementation(),
    }
    out = REPO_ROOT / "a2rs" / "_build_info.json"
    out.write_text(json.dumps(info, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"wrote {out}: {info['backend']} backend, lock {str(info['lock_sha256'])[:12]}…")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
