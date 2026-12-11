# FROZEN — see tests/FROZEN_MANIFEST.sha256 — do not edit (Test Challenge Rule)
"""T-003: NoteEvent invariants: offset > onset >= 0, 0 <= midi <= 127, 0 <= velocity <= 1.

Req: D-002. Hypothesis property test; green at the red run (D-024 item 3).
"""

import hypothesis.strategies as st
from hypothesis import given

import pytest

from a2rs.types import NoteEvent


@given(
    onset=st.floats(min_value=0.0, max_value=1e6, allow_nan=False, allow_infinity=False),
    length=st.floats(min_value=1e-9, max_value=1e6, allow_nan=False, allow_infinity=False),
    midi=st.integers(min_value=0, max_value=127),
    velocity=st.floats(min_value=0.0, max_value=1.0, allow_nan=False, allow_infinity=False),
)
def test_T003_valid_invariants(onset, length, midi, velocity):
    n = NoteEvent(onset=onset, offset=onset + length, midi=midi, velocity=velocity)
    assert n.offset > n.onset >= 0
    assert 0 <= n.midi <= 127
    assert 0.0 <= n.velocity <= 1.0


@pytest.mark.parametrize(
    "kwargs",
    [
        {"onset": -0.1, "offset": 0.5, "midi": 60, "velocity": 0.5},
        {"onset": 0.5, "offset": 0.5, "midi": 60, "velocity": 0.5},
        {"onset": 0.5, "offset": 0.4, "midi": 60, "velocity": 0.5},
        {"onset": 0.0, "offset": 0.5, "midi": 128, "velocity": 0.5},
        {"onset": 0.0, "offset": 0.5, "midi": -1, "velocity": 0.5},
        {"onset": 0.0, "offset": 0.5, "midi": 60, "velocity": 1.5},
        {"onset": 0.0, "offset": 0.5, "midi": 60, "velocity": -0.1},
    ],
)
def test_T003_invalid_raises(kwargs):
    with pytest.raises(ValueError):
        NoteEvent(**kwargs)
