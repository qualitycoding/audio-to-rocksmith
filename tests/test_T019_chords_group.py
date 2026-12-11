# FROZEN — see tests/FROZEN_MANIFEST.sha256 — do not edit (Test Challenge Rule)
"""T-019: chords.group clustering rules (D-009b / D-028 item 19 look-ahead first).

- onsets 30 ms apart grouped (inclusive: gap <= window + 1e-9), 31 ms apart not
- chain 0/25/50 ms -> one cluster
- ascending strum with 35 ms gaps over 70 ms -> one cluster
- non-monotone 70 ms spread -> not one cluster
Req: D-009b; D-026 item 17 (gap tolerance 1e-9); D-029 item 8 (strict monotone).
"""

from a2rs.chords import group
from a2rs.types import NoteEvent


def _events(*onsets):
    return [NoteEvent(onset=t, offset=t + 0.3, midi=60 + i, velocity=0.6) for i, t in enumerate(onsets)]


def test_T019_30ms_grouped_31ms_not():
    assert len(group(_events(0.0, 0.030))) == 1
    assert len(group(_events(0.0, 0.031))) == 2


def test_T019_chain():
    assert len(group(_events(0.0, 0.025, 0.050))) == 1


def test_T019_ascending_strum():
    # 35 ms gaps, 70 ms total spread, strictly ascending pitches -> one cluster
    assert len(group(_events(0.0, 0.035, 0.070))) == 1


def test_T019_non_monotone_not_strum():
    e = _events(0.0, 0.035, 0.070)
    e[1], e[2] = e[2], e[1]  # non-monotone pitch order
    assert len(group(e)) != 1
