"""Offline accuracy benchmark (D-012). Stub written in S-003; owned by S-010.

CLI: benchmark.py --datasets DIR --out results/ [--tune | --final] [--instrument guitar|bass|both]
Bench-only packages are imported inside functions (D-025 item 12); the pure checks
live in frozen tests/helpers/benchmark_checks.py.
"""

from __future__ import annotations

import argparse


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--datasets", required=True)
    parser.add_argument("--out", default="results")
    parser.add_argument("--tune", action="store_true")
    parser.add_argument("--final", action="store_true")
    parser.add_argument("--instrument", choices=["guitar", "bass", "both"], default="both")
    args = parser.parse_args()
    raise NotImplementedError("scripts/benchmark.py is implemented in S-010")


if __name__ == "__main__":
    raise SystemExit(main())
