#!/usr/bin/env python3
"""Fetch the vendored runtime assets into A2RS_ASSET_DIR (D-029 item 5).

Reads scripts/assets.json (name, pinned URL, SHA-256), downloads each asset
whose hash is declared, verifies it, and records the download in
<dir>/.manifest.json. Standard library only.
"""

from __future__ import annotations

import hashlib
import json
import os
import sys
import urllib.request
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
ASSETS_JSON = REPO_ROOT / "scripts" / "assets.json"


def default_asset_dir() -> str:
    override = os.environ.get("A2RS_ASSET_DIR")
    if override:
        return override
    try:
        import platformdirs

        return str(Path(platformdirs.user_data_dir("a2rs")) / "assets")
    except ImportError:
        # platformdirs is a declared runtime dep; bare-interpreter fallback:
        return str(Path.home() / ".local" / "share" / "a2rs" / "assets")


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    spec = json.loads(ASSETS_JSON.read_text(encoding="utf-8"))
    base = spec["base_url"].rstrip("/")
    dest = Path(default_asset_dir())
    dest.mkdir(parents=True, exist_ok=True)

    manifest: dict[str, str] = {}
    manifest_path = dest / ".manifest.json"
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

    failures = 0
    for name, entry in spec["assets"].items():
        expected = entry.get("sha256")
        target = dest / name
        url = f"{base}/{entry['path']}"
        if target.exists() and expected and sha256(target) == expected:
            manifest[name] = expected
            print(f"ok (cached) {name}")
            continue
        print(f"fetching {name} …")
        try:
            with urllib.request.urlopen(url, timeout=120) as resp:
                data = resp.read()
        except Exception as exc:  # noqa: BLE001 - report and continue
            print(f"FAIL {name}: {exc}", file=sys.stderr)
            failures += 1
            continue
        if expected:
            actual = hashlib.sha256(data).hexdigest()
            if actual != expected:
                print(f"FAIL {name}: sha256 mismatch ({actual})", file=sys.stderr)
                failures += 1
                continue
        target.write_bytes(data)
        manifest[name] = expected or hashlib.sha256(data).hexdigest()
        print(f"ok {name} ({len(data)} bytes)")

    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    if failures:
        print(f"{failures} asset(s) failed", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
