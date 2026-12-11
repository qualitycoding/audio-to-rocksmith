"""a2rs.state — work-dir resume state (D-013, SCHEMAS.md `state.json`).

`state.json` = `{schema_version, stage, audio_sha256, params_sha256,
stages_done, utc}`; written atomically after every stage so a fault mid-run
leaves a consistent resume point (T-051).
"""

from __future__ import annotations

import hashlib
import json
import time
from pathlib import Path
from typing import Any

from .io import atomic_write

SCHEMA_VERSION = 1

# CLI parameters that affect output, hashed per D-024 item 18.
_HASHED_PARAMS = (
    "instrument", "tuning", "capo", "max_fret", "bpm", "first_beat",
    "time_signature", "auto_tuning", "audio_offset", "drop_early_notes",
    "strict", "force",
)


def new(audio_sha256: str, params_sha256: str) -> dict[str, Any]:
    return {
        "schema_version": SCHEMA_VERSION,
        "stage": "load",
        "audio_sha256": audio_sha256,
        "params_sha256": params_sha256,
        "stages_done": [],
        "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }


def params_sha256(args: Any, instrument_params: dict[str, Any]) -> str:
    """SHA-256 of canonical JSON of the params.json values for the instrument
    plus every CLI parameter that affects output (D-024 item 18)."""
    payload = {k: getattr(args, k, None) for k in _HASHED_PARAMS}
    payload["params"] = instrument_params
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"),
                           default=str)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def write(path: Path, state: dict[str, Any]) -> None:
    atomic_write(Path(path),
                 (json.dumps(state, indent=2, sort_keys=True) + "\n").encode("utf-8"))


def load(path: Path) -> dict[str, Any] | None:
    p = Path(path)
    if not p.exists():
        return None
    state = json.loads(p.read_text())
    if state.get("schema_version") != SCHEMA_VERSION:
        return None
    return state
