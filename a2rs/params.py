"""a2rs.params — interface stub (D-002). Implemented in S-011 (loader for params.json)."""

from __future__ import annotations

from .types import TranscribeParams


def load(instrument: str) -> TranscribeParams:
    """reads A2RS_PARAMS_PATH if set (D-025 item 5), else a2rs/params.json."""
    raise NotImplementedError
