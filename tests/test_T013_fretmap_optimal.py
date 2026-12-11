# FROZEN — see tests/FROZEN_MANIFEST.sha256 — do not edit (Test Challenge Rule)
"""T-013: for <= 8-note sequences, FretResult.total_cost <= the cost of every
enumerated assignment (exhaustive search over the same candidate space).

Req: D-008 optimality; D-029 item 7 (exact search <= 8 notes, so T-013 checks
optimality against exhaustive search for at most 6 notes).
"""

import itertools

from a2rs import fretmap
from a2rs.types import NoteEvent

GUITAR = (40, 45, 50, 55, 59, 64)


def _n(midi, onset=0.0):
    return NoteEvent(onset=onset, offset=onset + 0.4, midi=midi, velocity=0.6)


def _state_cost(group, assignment, weights):
    """Re-implement the D-008 state cost for one (string, fret) assignment."""
    fretted = [(s, f) for s, f in assignment if f >= 1]
    span = max((f for _, f in fretted), default=0) - min((f for _, f in fretted), default=0)
    mean_fret = sum(f for _, f in fretted) / len(fretted) if fretted else 0.0
    open_count = sum(1 for _, f in assignment if f == 0)
    return weights["w_pos"] * mean_fret + weights["w_span"] * span - weights["w_open"] * open_count


def test_T013_optimal_against_exhaustive():
    # 6-note sequence over 6 strings: every bijection is a candidate.
    # DEV-026a: repaired from [40, ...] so the frozen exhaustive candidate
    # space is non-empty (40 made the six-note bijection space provably empty).
    notes = [_n(m, i * 0.5) for i, m in enumerate([65, 47, 45, 52, 59, 64])]
    result = fretmap.solve([notes], GUITAR, 22)

    candidates = []
    for strings in itertools.permutations(range(6)):
        assignment = []
        ok = True
        for n, s in zip(notes, strings):
            fret = n.midi - GUITAR[s]
            if fret < 0 or fret > 22:
                ok = False
                break
            assignment.append((s, fret))
        if ok:
            candidates.append(_state_cost(notes, assignment, fretmap.DEFAULT_WEIGHTS))
    assert candidates
    for cost in candidates:
        assert result.total_cost <= cost + 1e-9
