# FROZEN — see tests/FROZEN_MANIFEST.sha256 — do not edit (Test Challenge Rule)
"""T-027: pipeline.apply_lead_in (D-006a / D-024 item 3).

(a) wwise mode, first note at 0.2 s, 120 bpm 4/4: pad is a whole number of bars
    (2.0 s steps), downbeat phase preserved, the lead-in condition holds after the shift.
(b) wem mode: condition fails -> InputError; with audio_offset making it hold -> ok;
    with drop_early -> early notes dropped and counted.
Req: D-006a.
"""

import pytest

from a2rs.errors import InputError
from a2rs.pipeline import apply_lead_in
from a2rs.types import BeatGrid, NoteEvent


def _grid_120():
    ibi = 0.5
    beats = tuple(round(i * ibi, 6) for i in range(16))  # 8 s, b0 = 0
    return BeatGrid(beats=beats, downbeats=tuple(range(0, 16, 4)), ts=(4, 4))


def test_T027a_wwise_pad_whole_bars():
    events = [NoteEvent(onset=0.2, offset=0.6, midi=40, velocity=0.6)]
    out = apply_lead_in(_grid_120(), events, "wwise")
    assert out.pad_s > 0
    assert out.pad_s % 2.0 == pytest.approx(0.0)  # whole bars at 120 bpm 4/4
    # every event shifted by the pad
    assert out.events[0].onset == pytest.approx(0.2 + out.pad_s)
    # lead-in condition holds: some downbeat D in [b0+bar, t0']
    t0 = out.events[0].onset
    ok = any(out.grid.beats[d] + 2.0 <= t0 + 1e-9 for d in out.grid.downbeats)
    assert ok
    # downbeat phase preserved
    for d in out.grid.downbeats:
        assert out.grid.beats[d] % 2.0 == pytest.approx(0.0)


def test_T027b_wem_fails_and_offset_saves():
    events = [NoteEvent(onset=0.2, offset=0.6, midi=40, velocity=0.6)]
    with pytest.raises(InputError):
        apply_lead_in(_grid_120(), events, "wem")
    out = apply_lead_in(_grid_120(), events, "wem", audio_offset=2.0)
    assert out.pad_s == 0.0
    assert out.offset_s == 2.0
    assert out.events[0].onset == pytest.approx(2.2)


def test_T027b_drop_early():
    events = [
        NoteEvent(onset=0.2, offset=0.6, midi=40, velocity=0.6),
        NoteEvent(onset=3.0, offset=3.4, midi=45, velocity=0.6),
    ]
    out = apply_lead_in(_grid_120(), events, "wem", drop_early=True)
    assert out.dropped_early == 1
    assert len(out.events) == 1
