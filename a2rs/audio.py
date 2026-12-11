"""a2rs.audio — interface stub (D-002). Implemented in S-011."""

from __future__ import annotations

from pathlib import Path

import numpy as np


def load(path: Path) -> tuple[np.ndarray, int]:
    """(path) -> (mono float32 audio, original sample rate); raises InputError (D-002)."""
    raise NotImplementedError
