"""Backend probe (D-028 item 24).

Detects which basic-pitch inference backend is installed for this
environment: TensorFlow (Linux/Windows) or CoreML (macOS). No third-party
imports at module scope — this module must be importable in a bare
interpreter so CI can record the backend before installing the stack.
"""

from __future__ import annotations

import importlib.util
from typing import Literal

Backend = Literal["tensorflow", "coreml", "none"]


def probe() -> Backend:
    """Return the installed inference backend name."""
    if importlib.util.find_spec("tensorflow") is not None:
        return "tensorflow"
    if importlib.util.find_spec("coremltools") is not None:
        return "coreml"
    return "none"
