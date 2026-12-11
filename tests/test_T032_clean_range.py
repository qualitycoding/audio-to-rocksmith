# FROZEN — see tests/FROZEN_MANIFEST.sha256 — do not edit (Test Challenge Rule)
"""T-032: clean out-of-range handling and the integer dropped-fraction rule (n = 200
events after min-duration): 1 dropped -> ok even with --strict; 6 (3 %) -> ok without
--strict, RangeError with it; 12 (6 %) -> warning only without --strict; 25 (12.5 %)
-> RangeError. --auto-tuning selects Drop D for a D2 note.

Req: D-007; Decision: D-024 item 1.
"""

import pytest

from a2rs import clean
from a2rs.errors import RangeError
from a2rs.types import NoteEvent, TranscribeParams

GUITAR = (40, 45, 50, 55, 59, 64)
PARAMS = TranscribeParams(onset_threshold=0.5, frame_threshold=0.3, minimum_note_length_ms=58)


def _events(n, out_of_range):
    events = []
    for i in range(n):
        midi = 30 if i < out_of_range else 60  # 30 is below the guitar's low E (40)
        events.append(NoteEvent(onset=i * 0.1, offset=i * 0.1 + 0.4, midi=midi, velocity=0.6))
    return events


def test_T032_one_dropped_ok_with_strict():
    result = clean.run(_events(200, 1), "guitar", GUITAR, 22, 0, False, PARAMS, strict=True)
    assert result.dropped == 1


def test_T032_three_percent():
    result = clean.run(_events(200, 6), "guitar", GUITAR, 22, 0, False, PARAMS)
    assert result.dropped == 6
    assert result.warnings == [] or all("dropped" not in w.lower() for w in result.warnings)
    with pytest.raises(RangeError):
        clean.run(_events(200, 6), "guitar", GUITAR, 22, 0, False, PARAMS, strict=True)


def test_T032_six_percent_warning():
    result = clean.run(_events(200, 12), "guitar", GUITAR, 22, 0, False, PARAMS)
    assert result.dropped == 12
    assert any("dropped" in w.lower() for w in result.warnings)
    with pytest.raises(RangeError):
        clean.run(_events(200, 12), "guitar", GUITAR, 22, 0, False, PARAMS, strict=True)


def test_T032_twelve_and_half_percent():
    with pytest.raises(RangeError):
        clean.run(_events(200, 25), "guitar", GUITAR, 22, 0, False, PARAMS)


def test_T032_auto_tuning_drop_d():
    """D2 (38) is 2 semitones below the low E string: Drop D makes it playable."""
    d2 = NoteEvent(onset=0.0, offset=0.4, midi=38, velocity=0.6)
    e2 = NoteEvent(onset=0.5, offset=0.9, midi=40, velocity=0.6)
    result = clean.run([d2, e2], "guitar", GUITAR, 22, 0, True, PARAMS)
    assert result.tuning == (38, 45, 50, 55, 59, 64)  # Drop D
    assert {e.midi for e in result.events} == {38, 40}
    assert result.dropped == 0
