"""a2rs.fretmap — D-008 fret mapping (exact candidate search + path-centroid DP)."""

from __future__ import annotations

import itertools
from dataclasses import dataclass

from .types import FretResult, FretNote, NoteEvent, Tuning

MAX_SPAN = 4  # D-023 item 19
DEFAULT_WEIGHTS = {"w_pos": 0.2, "w_span": 1.0, "w_open": 0.3, "w_move": 1.0, "w_str": 0.2}
_EXACT_NOTE_LIMIT = 8  # D-029 item 7
_STATE_CAP = 10000     # D-008 cap, raised only if T-013 requires it
_BEAM_WIDTH = 64       # D-029 item 7 for generic >8-note groups
_GROUP_SPAN_MAX = 0.080


@dataclass(frozen=True)
class _State:
    notes: tuple[FretNote, ...]
    cost: float
    centroid: float       # mean fret of this state's fretted notes (0 if none)
    mean_string: float    # mean string index of all notes in this state


def _candidates(note: NoteEvent, tuning: Tuning, max_fret: int, capo: int) -> dict[int, int]:
    """Valid (string -> written fret) choices for one note under D-008 capo rules."""
    out: dict[int, int] = {}
    for s, open_midi in enumerate(tuning):
        d = note.midi - open_midi
        if d == capo:
            out[s] = 0  # capo'd open string is written fret 0
        elif capo + 1 <= d <= max_fret:
            out[s] = d
    return out


def _state_from_assignment(
    events: list[NoteEvent],
    assignment: tuple[tuple[int, int], ...],
    weights: dict[str, float],
) -> _State:
    notes = tuple(FretNote(event=e, string=s, fret=f) for e, (s, f) in zip(events, assignment))
    fretted = [fn.fret for fn in notes if fn.fret >= 1]
    span = max(fretted) - min(fretted) if fretted else 0
    mean_fret = sum(fretted) / len(fretted) if fretted else 0.0
    open_count = sum(1 for fn in notes if fn.fret == 0)
    cost = weights["w_pos"] * mean_fret + weights["w_span"] * span - weights["w_open"] * open_count
    return _State(
        notes=notes,
        cost=cost,
        centroid=mean_fret,
        mean_string=sum(fn.string for fn in notes) / len(notes),
    )


def _states_for_group(
    events: list[NoteEvent],
    tuning: Tuning,
    max_fret: int,
    capo: int,
    weights: dict[str, float],
) -> list[_State]:
    if not events:
        return [_State((), 0.0, 0.0, 0.0)]

    cand = [_candidates(e, tuning, max_fret, capo) for e in events]
    if any(not c for c in cand):
        return []

    n = len(events)
    m = len(tuning)
    if n > m:
        return []

    states: list[_State] = []
    if n <= _EXACT_NOTE_LIMIT:
        # Exact candidate-space search for groups of at most 8 notes (D-029
        # item 7), ordered by state cost then lexicographic assignment.
        for strings in itertools.permutations(range(m), n):
            assignment: list[tuple[int, int]] = []
            ok = True
            for i, s in enumerate(strings):
                fret = cand[i].get(s)
                if fret is None:
                    ok = False
                    break
                assignment.append((s, fret))
            if not ok:
                continue
            fretted = [f for _, f in assignment if f >= 1]
            if fretted and max(fretted) - min(fretted) > MAX_SPAN:
                continue
            states.append(_state_from_assignment(events, tuple(assignment), weights))
        states.sort(key=lambda st: (st.cost, tuple((fn.string, fn.fret) for fn in st.notes)))
        return states[:_STATE_CAP]

    # Generic deterministic beam for custom tunings with >8 playable notes.
    partial: list[list[tuple[int, int]]] = [[]]
    for i in range(n):
        nxt: list[list[tuple[int, int]]] = []
        for p in partial:
            used = {s for s, _ in p}
            for s, fret in sorted(cand[i].items()):
                if s not in used:
                    nxt.append(p + [(s, fret)])
        scored = []
        for p in nxt:
            fretted = [f for _, f in p if f >= 1]
            if fretted and max(fretted) - min(fretted) > MAX_SPAN:
                continue
            mean_fret = sum(fretted) / len(fretted) if fretted else 0.0
            span = max(fretted) - min(fretted) if fretted else 0
            open_count = sum(1 for _, f in p if f == 0)
            partial_cost = weights["w_pos"] * mean_fret + weights["w_span"] * span - weights["w_open"] * open_count
            scored.append((partial_cost, p))
        scored.sort(key=lambda x: (x[0], x[1]))
        partial = [p for _, p in scored[:_BEAM_WIDTH]]
    for p in partial:
        fretted = [f for _, f in p if f >= 1]
        if fretted and max(fretted) - min(fretted) > MAX_SPAN:
            continue
        states.append(_state_from_assignment(events, tuple(p), weights))
    states.sort(key=lambda st: (st.cost, tuple((fn.string, fn.fret) for fn in st.notes)))
    return states[:_STATE_CAP]


def _split_overspread_groups(groups: list[list[NoteEvent]]) -> list[list[NoteEvent]]:
    """Defensive input normalisation: a chord group's onsets span <= 80 ms.

    `chords.group` already enforces that bound. Calls that hand `solve` a
    monophonic sequence (one note per onset) are normalised to singleton groups.
    """
    out: list[list[NoteEvent]] = []
    for group in groups:
        if len(group) > 1 and max(e.onset for e in group) - min(e.onset for e in group) > _GROUP_SPAN_MAX + 1e-9:
            out.extend([[e] for e in group])
        else:
            out.append(list(group))
    return out


def solve(
    groups: list[list[NoteEvent]],
    tuning: Tuning,
    max_fret: int,
    capo: int = 0,
    weights: dict[str, float] = DEFAULT_WEIGHTS,
) -> FretResult:
    """Map note groups to strings/frets with D-008 costs and capo semantics."""
    prepared: list[tuple[list[NoteEvent], list[_State]]] = []
    dropped = 0
    for original in _split_overspread_groups(groups):
        events = list(original)
        states = _states_for_group(events, tuning, max_fret, capo, weights)
        while not states and events:
            k = max(range(len(events)), key=lambda i: (events[i].midi, i))
            events.pop(k)
            dropped += 1
            states = _states_for_group(events, tuning, max_fret, capo, weights)
        prepared.append((events, states))

    # Forward exact DP over (state, carried-centroid) entries. Keeping the
    # carried centroid in the key implements D-029 item 7/CR-908 for all-open
    # groups instead of collapsing paths that differ only in carried position.
    layers: list[list[tuple[float, _State, float, int | None]] | None] = []
    for events, states in prepared:
        if not events or not states:
            layers.append(None)
            continue
        if not any(layer is not None for layer in layers):
            layers.append([(st.cost, st, st.centroid, None) for st in states])
            continue
        prev_layer = next(layer for layer in reversed(layers) if layer is not None)
        best: dict[tuple[int, float], tuple[float, _State, float, int | None]] = {}
        for si, st in enumerate(states):
            has_fretted = any(fn.fret >= 1 for fn in st.notes)
            for pi, (prev_cost, prev, carried, _) in enumerate(prev_layer):
                current_centroid = st.centroid if has_fretted else carried
                transition = weights["w_move"] * abs(current_centroid - carried)
                transition += weights["w_str"] * abs(st.mean_string - prev.mean_string)
                total = prev_cost + st.cost + transition
                key = (si, current_centroid)
                old = best.get(key)
                if old is None or total < old[0] - 1e-12:
                    best[key] = (total, st, current_centroid, pi)
        layer = list(best.values())
        layer.sort(key=lambda ent: (ent[0], tuple((fn.string, fn.fret) for fn in ent[1].notes)))
        layers.append(layer)

    solved: list[list[FretNote] | None] = [None] * len(prepared)
    total_cost = 0.0
    last_layer_idx = next((i for i in range(len(layers) - 1, -1, -1) if layers[i]), None)
    if last_layer_idx is not None:
        last_layer = layers[last_layer_idx]
        idx = min(
            range(len(last_layer)),
            key=lambda i: (last_layer[i][0], tuple((fn.string, fn.fret) for fn in last_layer[i][1].notes)),
        )
        total_cost = last_layer[idx][0]
        for gi in range(len(layers) - 1, -1, -1):
            layer = layers[gi]
            if layer is None:
                solved[gi] = []
                continue
            _, st, _, prev_idx = layer[idx]
            solved[gi] = list(st.notes)
            idx = prev_idx if prev_idx is not None else 0
    return FretResult(
        groups=[group if group is not None else [] for group in solved],
        total_cost=total_cost,
        dropped=dropped,
        warnings=[],
    )
