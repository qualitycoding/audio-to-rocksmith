# FROZEN — see tests/FROZEN_MANIFEST.sha256 — do not edit (Test Challenge Rule)
"""Shared pytest configuration (D-023 item 2, D-027 item 2).

- adds scripts/ to sys.path so tests can import scripts/benchmark.py and
  scripts/wwise_selftest.py;
- skips @pytest.mark.datasets tests when A2RS_DATASETS is unset (SPEC.md);
- skips @pytest.mark.linux_tf tests unless Linux + TensorFlow backend.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))


def pytest_collection_modifyitems(items):
    datasets_unset = not os.environ.get("A2RS_DATASETS")
    linux_tf_ok = _linux_tf_available()
    skip_datasets = pytest.mark.skip(reason="A2RS_DATASETS unset")
    skip_linux_tf = pytest.mark.skip(reason="requires Linux + TensorFlow backend")
    for item in items:
        if datasets_unset and item.get_closest_marker("datasets"):
            item.add_marker(skip_datasets)
        if not linux_tf_ok and item.get_closest_marker("linux_tf"):
            item.add_marker(skip_linux_tf)


def _linux_tf_available() -> bool:
    if sys.platform != "linux":
        return False
    try:
        import tensorflow  # noqa: F401
    except Exception:
        return False
    return True
