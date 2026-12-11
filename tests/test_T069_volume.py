# FROZEN — see tests/FROZEN_MANIFEST.sha256 — do not edit (Test Challenge Rule)
"""T-069: package.volume.compute == -0.2 for the BWV0573 wav and flac variants; ogg
within 0.1 unless tests/fixtures/generated/loudness.json records volume -0.2.

Req: D-019; Decision: D-025 item 10, D-026 item 6, D-027 item 7.
"""

import json
from pathlib import Path

from a2rs.package.volume import compute
from tests.helpers import paths

GENERATED = Path(__file__).parent / "fixtures" / "generated"
LOUDNESS = json.loads((GENERATED / "loudness.json").read_text())


def test_T069_wav_flac_exact():
    assert compute(paths.resolve("bwv0573_wave")) == -0.2
    assert compute(paths.resolve("bwv0573_flac")) == -0.2


def test_T069_ogg():
    ogg_volume = LOUDNESS["ogg"]["volume"]
    if ogg_volume == -0.2:
        assert compute(paths.resolve("bwv0573_ogg")) == -0.2
    else:
        assert abs(compute(paths.resolve("bwv0573_ogg")) - (-0.2)) <= 0.1
