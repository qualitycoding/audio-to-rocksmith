"""a2rs.provenance — the D-014 provenance block (S-011).

Every notes.json / report.json / benchmark result embeds these fields.
Values that cannot be determined (plain wheel, unvendored source tree,
backend not yet importable) fall back to the documented sentinels
("unknown" / "unvendored"), never to an exception.
"""

from __future__ import annotations

import datetime
import json
import os
import platform
from pathlib import Path

_BUILD_INFO = Path(__file__).resolve().parent / "_build_info.json"
_VENDORED = Path(__file__).resolve().parent / "_vendor" / "VENDORED.md"


def _build_info() -> dict:
    try:
        return json.loads(_BUILD_INFO.read_text(encoding="utf-8"))
    except OSError:
        return {}


def _git_commit() -> str:
    import subprocess

    try:
        out = subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=Path(__file__).resolve().parents[1],
            stderr=subprocess.DEVNULL, text=True, timeout=10)
        return out.strip() or "unknown"
    except Exception:
        return "unknown"


def _basic_pitch() -> tuple[str, str]:
    try:
        import basic_pitch
        version = getattr(basic_pitch, "__version__", "unknown")
        try:
            import tensorflow  # noqa: F401
            backend = "tensorflow"
        except ImportError:
            try:
                import coremltools  # noqa: F401
                backend = "coreml"
            except ImportError:
                backend = "unknown"
        return str(version), backend
    except ImportError:
        return "unknown", "unknown"


def collect(cli_args: dict) -> dict:
    """D-014: every provenance field with SCHEMAS.md types ("unknown" accepted)."""
    info = _build_info()
    bp_version, bp_backend = _basic_pitch()
    try:
        vendored = _VENDORED.read_text(encoding="utf-8").splitlines()[0].strip() or "unvendored"
    except OSError:
        vendored = "unvendored"
    return {
        "git_commit": info.get("git_commit", _git_commit()),
        "lock_sha256": info.get("lock_sha256", "unknown"),
        "seed": int(cli_args.get("seed", 0) or 0),
        "cli": dict(cli_args),
        "utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "hardware": platform.machine(),
        "cpu_count": os.cpu_count() or 0,
        "omp_num_threads": os.environ.get("OMP_NUM_THREADS", "unknown"),
        "basic_pitch_version": bp_version,
        "basic_pitch_backend": bp_backend,
        "vendored_rocksmith_commit": vendored,
        "params_path": cli_args.get("params_path"),
    }
