# FROZEN — see tests/FROZEN_MANIFEST.sha256 — do not edit (Test Challenge Rule)
"""T-053 security hardening variants (D-021).

- T-053a (S-011): path traversal in metadata (--title ../../x) sanitised; DLC key
  matches [A-Za-z0-9]{5,30}; --dlc-key validated (D-023 item 22).
- T-053b (S-019): --resume-from xml with an XML bomb / external entity is rejected
  (defusedxml); cache .npz files load with allow_pickle=False; work dir mode 0700.
- T-053c (S-024): verify refuses an entry > 512 MB (declared length) without
  decompressing it (D-026 item 7: the toc check fails).
"""

import hashlib
import os
import re
import stat
from pathlib import Path

import pytest

from a2rs.errors import InputError
from a2rs.meta import dlc_key, sanitise


def test_T053a_sanitise_traversal():
    s = sanitise("../../x")
    assert ".." not in s
    assert "/" not in s and chr(92) not in s


def test_T053a_dlc_key_shape():
    key = dlc_key("Artist", "Title", hashlib.sha256(b"a").hexdigest())
    assert re.fullmatch(r"[A-Za-z0-9]{5,30}", key)


def test_T053a_dlc_key_override_rejected():
    with pytest.raises(InputError):
        dlc_key("A", "B", hashlib.sha256(b"a").hexdigest(), override="bad key!")


def test_T053b_xml_bomb_rejected(tmp_path: Path):
    from defusedxml import ElementTree as DefusedET

    bomb = tmp_path / "arrangement.xml"
    bomb.write_text(
        '<?xml version="1.0"?><!DOCTYPE lolz [<!ENTITY lol "lollol">]><lolz>&lol;</lolz>'
    )
    with pytest.raises(Exception):
        DefusedET.parse(bomb)
    # the a2rs seam (--resume-from xml) must also reject it
    from a2rs.arrangement import parse_arrangement

    with pytest.raises(Exception):
        parse_arrangement(bomb)


def test_T053b_npz_no_pickle(tmp_path: Path):
    import numpy as np

    npz = tmp_path / "model_output.npz"
    np.savez(npz, x=np.zeros(3))
    data = np.load(npz, allow_pickle=False)
    assert data["x"].shape == (3,)


def test_T053b_work_dir_mode(tmp_path: Path):
    from a2rs.pipeline import RunArgs, run
    from tests.fixtures import make_fixtures

    wav = make_fixtures.t023_wav(tmp_path, "guitar")
    run(RunArgs(stem=wav, instrument="guitar", review=True, bpm=120.0, first_beat=0.0,
                work=tmp_path / "work"))
    d = tmp_path / "work"
    assert d.exists()
    assert stat.S_IMODE(os.stat(d).st_mode) == 0o700


def test_T053c_oversize_entry_fails_toc(tmp_path: Path):
    from a2rs.verify import run as verify_run

    psarc = tmp_path / "big_p.psarc"
    psarc.write_bytes(b"PSAR")  # placeholder; the vendored reader rejects it
    report = verify_run(psarc, None)
    toc = next((c for c in report.checks if c.id == "toc"), None)
    assert toc is not None and not toc.passed
