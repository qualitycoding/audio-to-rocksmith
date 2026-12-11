# FROZEN — see tests/FROZEN_MANIFEST.sha256 — do not edit (Test Challenge Rule)
"""Pure benchmark checks (D-023 item 1). scripts/benchmark.py imports these and cannot grade itself."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path


def check_tuning_log(params_path: str | Path) -> list[str]:
    """Return problems: tuning_log entries with a set other than guitarset-tuning (T-040)."""
    problems: list[str] = []
    data = json.loads(Path(params_path).read_text(encoding="utf-8"))
    for i, entry in enumerate(data.get("tuning_log", [])):
        if entry.get("set") != "guitarset-tuning":
            problems.append(f"tuning_log[{i}].set = {entry.get('set')!r}")
    return problems


def cache_key(path: str | Path, lock_hash: str) -> str:
    """Transcription cache key: SHA-256(audio) + lock hash (D-014, D-023 item 1)."""
    audio_sha = hashlib.sha256(Path(path).read_bytes()).hexdigest()
    return f"{audio_sha}:{lock_hash}"


def micro_f1(counts: list[tuple[int, int, int]]) -> float:
    """Micro-averaged note F1 from summed (tp, fp, fn) match_notes counts (D-012)."""
    tp = sum(c[0] for c in counts)
    fp = sum(c[1] for c in counts)
    fn = sum(c[2] for c in counts)
    if tp == 0:
        return 0.0
    p = tp / (tp + fp)
    r = tp / (tp + fn)
    return 2 * p * r / (p + r)
