# FROZEN — see tests/FROZEN_MANIFEST.sha256 — do not edit (Test Challenge Rule)
"""T-050 (library level): missing Wwise -> WwiseNotFound (exit_code 11) with a message
naming the verified versions and install steps; failing fake console -> WwiseFailed (12).

Req: D-019, D-025 item 13; Decision: D-024 item 16 (A2RS_WWISE_SEARCH=none).
"""

from pathlib import Path

import pytest

from a2rs import wwise
from a2rs.errors import WwiseFailed, WwiseNotFound


def test_T050_not_found(tmp_path: Path, monkeypatch):
    monkeypatch.setenv("WWISEROOT", str(tmp_path / "empty"))
    monkeypatch.setenv("A2RS_WWISE_SEARCH", "none")
    with pytest.raises(WwiseNotFound) as exc:
        wwise.convert(tmp_path / "in.wav", tmp_path / "out.wem")
    assert exc.value.exit_code == 11
    for year in ("2019", "2021", "2022", "2023"):
        assert year in str(exc.value)


def test_T050_failing_console(tmp_path: Path, monkeypatch):
    console = tmp_path / "WwiseConsole"
    console.write_text("#!/bin/sh\nexit 1\n")
    monkeypatch.setenv("A2RS_WWISE_CONSOLE", str(console))
    monkeypatch.setenv("A2RS_WWISE_VERSION", "2021")
    monkeypatch.setenv("A2RS_WWISE_RUNNER", "direct")
    monkeypatch.setenv("A2RS_WWISE_SEARCH", "none")
    monkeypatch.setenv("WWISEROOT", str(tmp_path))
    with pytest.raises(WwiseFailed) as exc:
        wwise.convert(tmp_path / "in.wav", tmp_path / "out.wem", timeout_s=30)
    assert exc.value.exit_code == 12
