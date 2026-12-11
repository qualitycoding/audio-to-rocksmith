# FROZEN — see tests/FROZEN_MANIFEST.sha256 — do not edit (Test Challenge Rule)
"""T-065: vendored reader/writer: for every oracle SNG and reference SNG (unpacked,
packed_pc, packed_mac, instrumental), decrypt -> Song.parse -> Song.build ->
plaintext byte-identical; PSARC re-pack -> re-parse gives identical entry names and
decrypted/decompressed content; the crypto.py import emits no
CryptographyDeprecationWarning (filter scoped to that import).

Req: C-022; Decision: D-003.
"""

import warnings
from pathlib import Path

import pytest

from tests.helpers import paths

SNGS = ["unpacked_sng", "packed_pc", "packed_mac", "conversion_instrumental_sng"]
ORACLE_SNGS = sorted((Path(__file__).parent / "oracle" / "sng").glob("*.sng"))


@pytest.mark.parametrize("logical", SNGS)
def test_T065_sng_roundtrip(logical: str):
    from a2rs._vendor.rocksmith.sng import Song

    data = paths.resolve(logical).read_bytes()
    song = Song.parse(data)
    assert Song.build(song) == data


def test_T065_oracle_sngs_roundtrip():
    from a2rs._vendor.rocksmith.sng import Song

    for f in ORACLE_SNGS:
        song = Song.parse(f.read_bytes())
        assert Song.build(song) == f.read_bytes(), f.name


def test_T065_psarc_repack(tmp_path: Path):
    from a2rs._vendor.rocksmith.psarc import PSARC

    src = paths.resolve("psarc_test_p")
    arc = PSARC(str(src))
    names = arc.file_names()
    out = tmp_path / "repack.psarc"  # DEV-031a: /dev/null discards; reparse needs real bytes
    arc.repack(str(out))
    arc2 = PSARC(str(out))
    assert set(arc2.file_names()) == set(names)
    for n in names:
        assert arc2.read(n) == arc.read(n)


def test_T065_no_deprecation_warning():
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        import a2rs._vendor.rocksmith.crypto  # noqa: F401

    from cryptography.utils import CryptographyDeprecationWarning

    assert not [w for w in caught if issubclass(w.category, CryptographyDeprecationWarning)]
