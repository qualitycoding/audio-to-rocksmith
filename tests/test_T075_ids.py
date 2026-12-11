# FROZEN — see tests/FROZEN_MANIFEST.sha256 — do not edit (Test Challenge Rule)
"""T-075 DLC key and IDs variants (D-010a).

- T-075a (function level, S-022 evidence): meta.dlc_key and package.ids.load_or_draw.
- T-075b (CLI level, S-025 evidence): a2rs build rebuilt in the same work dir reuses
  the IDs; --new-ids draws fresh ones.
"""

import hashlib
import json
import re
from pathlib import Path

import pytest

from a2rs.cli import main
from a2rs.errors import InputError
from a2rs.meta import dlc_key
from a2rs.package.ids import load_or_draw
from tests.fixtures import make_fixtures


def _sha(s: str) -> str:
    return hashlib.sha256(s.encode()).hexdigest()


def test_T075a_key_differs_by_audio():
    k1 = dlc_key("Artist", "Title", _sha("stem-a"))
    k2 = dlc_key("Artist", "Title", _sha("stem-b"))
    assert k1 != k2
    assert dlc_key("Artist", "Title", _sha("stem-a")) == k1


def test_T075a_key_non_ascii():
    key = dlc_key("Björk", "Debut", _sha("x"))
    assert key.isascii()
    assert re.fullmatch(r"[A-Za-z0-9]{5,30}", key)


def test_T075a_key_invalid_override():
    with pytest.raises(InputError):
        dlc_key("A", "T", _sha("x"), override="../../bad!")


def test_T075a_load_or_draw_reuse_and_fresh(tmp_path: Path):
    work = tmp_path / "work"
    ids1, pid1, mid1 = load_or_draw(work, "A2RTXTIT00000000")
    ids2, pid2, mid2 = load_or_draw(work, "A2RTXTIT00000000")
    assert (ids1, pid1, mid1) == (ids2, pid2, mid2)
    ids3, pid3, mid3 = load_or_draw(work, "A2RTXTIT00000000", new_ids=True)
    assert pid3 != pid1
    ids4, pid4, mid4 = load_or_draw(tmp_path / "other", "A2RTXTIT00000000")
    assert pid4 != pid1
    all_ids = [b for ids in (ids1, ids3, ids4) for bank in (ids.main, ids.preview)
               for b in (bank.soundbank_id, bank.file_id, bank.sound_id, bank.parent_bus_id, bank.action_id)]
    assert all(0 <= i < 2**31 for i in all_ids)
    assert all(m < 2**31 for m in (mid1, mid3, mid4))


def _build(tmp_path: Path, extra: list[str]) -> None:
    wav = make_fixtures.t023_wav(tmp_path, "guitar")
    rc = main(["build", str(wav), "--instrument", "guitar", "--review",
               "--bpm", "120", "--first-beat", "0", "--work", str(tmp_path / "work"), *extra])
    assert rc == 0


def test_T075b_cli_id_reuse_and_new(tmp_path: Path):
    _build(tmp_path, [])
    ids_file = tmp_path / "work" / "ids.json"
    assert ids_file.exists()
    first = json.loads(ids_file.read_text())
    _build(tmp_path, [])
    assert json.loads(ids_file.read_text()) == first
    _build(tmp_path, ["--new-ids"])
    second = json.loads(ids_file.read_text())
    assert second["persistent_id"] != first["persistent_id"]
