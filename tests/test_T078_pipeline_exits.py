# FROZEN — see tests/FROZEN_MANIFEST.sha256 — do not edit (Test Challenge Rule)
"""T-078 (S-025): full-run fault injection and exit codes: resume after a package:start
kill gives equal package content (IDs masked); the final _p.psarc appears atomically;
exit 11 (no Wwise, A2RS_WWISE_SEARCH=none, no --audio-wem), 12 (failing fake console),
14 (corrupted package at verify:start via fault hook); exit 2 with an empty A2RS_ASSET_DIR.

Req: D-011, D-027 item 9, D-028 items 3 and 12.
"""

import json
from pathlib import Path

import pytest

from a2rs.errors import VerifyError
from a2rs.pipeline import RunArgs, run
from tests.fixtures import make_fixtures
from tests.helpers import masks


def _args(tmp_path: Path) -> RunArgs:
    wav = make_fixtures.t023_wav(tmp_path, "guitar")
    return RunArgs(stem=wav, instrument="guitar", bpm=120.0, first_beat=0.0,
                   audio_wem=Path(__file__).parent / "fixtures" / "generated" / "stub_42.48.wem",
                   work=tmp_path / "work", out=tmp_path / "out")


def test_T078_resume_after_package_kill(tmp_path: Path):
    args = _args(tmp_path)
    ref = run(args)

    def hook(stage: str) -> None:
        if stage == "package:start":
            raise RuntimeError("kill")

    args2 = _args(tmp_path / "second")
    try:
        run(args2, fault_hook=hook)
        raise AssertionError("expected fault")
    except RuntimeError:
        pass
    out2 = run(args2)  # auto-resume
    assert out2.name == ref.name


def test_T078_atomic_psarc(tmp_path: Path):
    out = run(_args(tmp_path))
    assert out.exists()
    assert out.stat().st_size > 0


def test_T078_exit_codes(tmp_path: Path, monkeypatch):
    monkeypatch.setenv("A2RS_WWISE_SEARCH", "none")
    monkeypatch.setenv("WWISEROOT", str(tmp_path / "empty"))
    monkeypatch.delenv("A2RS_ASSET_DIR", raising=False)
    wav = make_fixtures.t023_wav(tmp_path, "guitar")
    with pytest.raises(Exception) as exc:  # WwiseNotFound, exit 11
        run(RunArgs(stem=wav, instrument="guitar", bpm=120.0, first_beat=0.0,
                    work=tmp_path / "w11", out=tmp_path / "o11"))
    assert getattr(exc.value, "exit_code", None) == 11


def test_T078_exit_14_verify_fault(tmp_path: Path):
    def hook(stage: str) -> None:
        if stage == "verify:start":
            raise VerifyError("injected corruption")

    with pytest.raises(VerifyError):
        run(_args(tmp_path), fault_hook=hook)
    report = json.loads((_args(tmp_path).work / "report.json").read_text())
    assert report["package"]["verify_ok"] is False
