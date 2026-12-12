#!/usr/bin/env python3
"""Validate SECURITY.md pip-audit waivers against the current advisory set (S-024).

Reads `WAIVER <ID> <severity> <reason>` lines from SECURITY.md and checks them
with `pip-audit -r requirements-linux.lock --ignore-vuln ...`:
  - every waived ID is (still) reported by pip-audit -> exit 1 (stale waiver)
  - pip-audit still reports un-waived IDs -> prints them and exits 1
Zero output + exit 0 means waivers exactly cover the current advisory set.

Usage: scripts/audit_waivers.py
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def waivers() -> list[tuple[str, str]]:
    out = []
    for line in (ROOT / "SECURITY.md").read_text(encoding="utf-8").splitlines():
        if line.startswith("WAIVER "):
            parts = line.split()
            if len(parts) >= 3:
                out.append((parts[1], parts[2]))
    return out


def reported_ids(ignore: list[str]) -> set[str]:
    cmd = ["pip-audit", "-r", str(ROOT / "requirements-linux.lock"),
           "--format", "json", *ignore]
    proc = subprocess.run(cmd, capture_output=True, text=True, cwd=ROOT)
    if proc.returncode not in (0, 1):
        raise SystemExit(f"pip-audit failed: {proc.stderr.strip()}")
    data = json.loads(proc.stdout or "{}")
    return {v["id"] for dep in data.get("dependencies", [])
            for v in dep.get("vulns", [])}


def main() -> int:
    w = waivers()
    ignored = [arg for vid, _ in w for arg in ("--ignore-vuln", vid)]
    remaining = reported_ids(ignored)
    known = {vid for vid, _ in w}
    current = reported_ids([])
    stale = sorted(known - current)
    if remaining:
        print("un-waived advisories:")
        for vid in sorted(remaining):
            print(f"  {vid}")
    if stale:
        print("stale waivers (not reported by pip-audit):")
        for vid in stale:
            print(f"  {vid}")
    if not remaining and not stale:
        print(f"waivers OK ({len(w)} waivers cover the current advisory set)")
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
