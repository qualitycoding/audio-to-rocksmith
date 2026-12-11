# FROZEN — see tests/FROZEN_MANIFEST.sha256 — do not edit (Test Challenge Rule)
"""Expected key/type lists for notes.json and report.json (SCHEMAS.md; T-072b)."""

from __future__ import annotations

# notes.json (SCHEMAS.md; times are original-audio seconds)
NOTES_JSON_KEYS = {
    "schema_version": int,
    "provenance": dict,
    "instrument": str,
    "tuning": list,
    "capo": int,
    "events": list,
    "fretted": list,
}
NOTES_EVENT_KEYS = {"onset": float, "offset": float, "midi": int, "velocity": float, "bend_cents": list}
NOTES_FRETTED_KEYS = {"onset": float, "offset": float, "midi": int, "velocity": float, "string": int, "fret": int}

# report.json (SCHEMAS.md; `package` optional; D-027 item 15 adds verify_ok/verify_failed)
REPORT_JSON_KEYS = {
    "schema_version": int,
    "provenance": dict,
    "lead_in": dict,
    "grid": dict,
    "counts": dict,
    "quality": dict,
    "warnings": list,
    "stages": list,
}
REPORT_LEAD_IN_KEYS = {"pad_s": float, "offset_s": float, "dropped_early": int, "first_downbeat_s": float}
REPORT_GRID_KEYS = {"beats": int, "bpm_median": float, "unsteady": bool}
REPORT_COUNTS_KEYS = {
    "events": int,
    "dropped": int,
    "dropped_fraction": float,
    "chords": int,
    "group_size_histogram": dict,
}
REPORT_QUALITY_KEYS = {"note_density": float, "low_velocity_fraction": float, "dropped_fraction": float}
REPORT_STAGE_KEYS = {"name": str, "seconds": float}
REPORT_PACKAGE_KEYS = {"psarc": str, "sha256": str, "wem_source": str, "wem_seconds": float}
PROVENANCE_KEYS = {
    "git_commit": str,
    "lock_sha256": str,
    "seed": int,
    "cli": dict,
    "utc": str,
    "hardware": str,
    "cpu_count": int,
    "omp_num_threads": str,
    "basic_pitch_version": str,
    "basic_pitch_backend": str,
    "vendored_rocksmith_commit": str,
    "params_path": (str, type(None)),
}
