#!/usr/bin/env python3
"""Static NFR-6 check for Windows (D-028 item 11).

The failing-dotnet-shim evidence cannot intercept `dotnet.exe` on Windows,
so this script asserts the string `dotnet` appears nowhere in the runtime
source, packaging metadata or locks.
"""

from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

GLOBS = [
    "a2rs/**/*.py",
    "pyproject.toml",
    "requirements*.lock",
]

# Allowed occurrences: this script itself and planning docs are not scanned.
def iter_files():
    for pattern in GLOBS:
        yield from REPO_ROOT.glob(pattern)


def main() -> int:
    bad: list[str] = []
    for path in iter_files():
        text = path.read_text(encoding="utf-8", errors="replace")
        for lineno, line in enumerate(text.splitlines(), 1):
            if "dotnet" in line.lower():
                bad.append(f"{path.relative_to(REPO_ROOT)}:{lineno}: {line.strip()[:120]}")
    if bad:
        print("FAIL: 'dotnet' references found (NFR-6):")
        for line in bad:
            print(" ", line)
        return 1
    print("OK: no 'dotnet' references in runtime source, pyproject.toml or locks")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
