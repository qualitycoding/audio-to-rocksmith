# FROZEN — see tests/FROZEN_MANIFEST.sha256 — do not edit (Test Challenge Rule)
"""T-002: audio.load raises InputError for MP3, 0-byte, truncated FLAC, silence,
> 20 min, and non-audio bytes with an audio extension (magic-byte check).

Req: security; Decision: D-002, D-011.
"""

from pathlib import Path

import pytest

from a2rs import audio
from a2rs.errors import InputError
from tests.fixtures import make_fixtures


@pytest.mark.parametrize(
    "name",
    ["mp3", "zero_byte", "truncated_flac", "silence", "too_long", "not_audio"],
)
def test_T002_rejects(tmp_path: Path, name: str):
    files = make_fixtures.small_audio_files(tmp_path)
    with pytest.raises(InputError):
        audio.load(files[name])
