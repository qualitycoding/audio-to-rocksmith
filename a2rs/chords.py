"""a2rs.chords — chord grouping (D-009b, D-028 item 19, D-029 item 8)."""

from __future__ import annotations

from .types import NoteEvent

_EPS = 1e-9
_STRUM_GAP = 0.040


def _strictly_monotone(pitches: list[int]) -> bool:
    if len(pitches) < 2:
        return True
    deltas = [b - a for a, b in zip(pitches, pitches[1:])]
    return all(d > 0 for d in deltas) or all(d < 0 for d in deltas)


def group(
    events: list[NoteEvent],
    window: float = 0.030,
    strum_max: float = 0.080,
    max_notes: int = 6,
) -> list[list[NoteEvent]]:
    """Group note onsets into chord clusters.

    Look-ahead first: from the first unassigned onset, a run of at least three
    consecutive onsets with gaps ≤ 40 ms, total span ≤ `strum_max` and strictly
    monotone pitch is one strum cluster (capped at `max_notes`; overflow starts
    a new group). Otherwise use 30 ms chaining to the previous cluster onset,
    inclusive (`window + 1e-9`), also capped by total spread and `max_notes`.
    """
    groups: list[list[NoteEvent]] = []
    i = 0
    n = len(events)
    while i < n:
        # Strum look-ahead. Extend the longest monotone run starting at i that
        # still satisfies the strum gap/span bounds.
        j = i
        while j + 1 < n:
            gap = events[j + 1].onset - events[j].onset
            span = events[j + 1].onset - events[i].onset
            if gap < -_EPS or gap > _STRUM_GAP + _EPS or span > strum_max + _EPS:
                break
            if not _strictly_monotone([e.midi for e in events[i:j + 2]]):
                break
            j += 1
        if j - i + 1 >= 3:
            end = min(j + 1, i + max_notes)
            groups.append(list(events[i:end]))
            i = end
            continue

        # 30 ms chaining, inclusive at the boundary.
        cluster = [events[i]]
        first_onset = events[i].onset
        i += 1
        while i < n and len(cluster) < max_notes:
            gap = events[i].onset - cluster[-1].onset
            span = events[i].onset - first_onset
            if gap < -_EPS or gap > window + _EPS or span > strum_max + _EPS:
                break
            cluster.append(events[i])
            i += 1
        groups.append(cluster)
    return groups
