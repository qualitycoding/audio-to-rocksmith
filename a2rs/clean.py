"""a2rs.clean — transcription cleanup (D-007, S-012).

Order: merge (same-pitch gap < 30 ms) → min duration → bass octave
suppression → range. The dropped fraction uses the integer rule on the
post-min-duration count (D-024 item 1): warning above 5 %, RangeError above
10 %, or above 1 % with --strict.
"""

from __future__ import annotations

from a2rs.errors import RangeError
from a2rs.types import AUTO_TUNING_ORDER, CleanResult, NoteEvent, TranscribeParams, TUNINGS

_MERGE_GAP_MS = 30.0
_OCTAVE_OVERLAP = 0.70


def _merge(events: list[NoteEvent]) -> list[NoteEvent]:
    by_pitch: dict[int, list[NoteEvent]] = {}
    for e in events:
        by_pitch.setdefault(e.midi, []).append(e)
    out: list[NoteEvent] = []
    for pitch, group in by_pitch.items():
        group.sort(key=lambda e: e.onset)
        cur = group[0]
        for nxt in group[1:]:
            gap = nxt.onset - cur.offset
            if 0 <= gap < _MERGE_GAP_MS / 1000.0:
                cur = NoteEvent(onset=cur.onset, offset=max(cur.offset, nxt.offset),
                                midi=pitch, velocity=max(cur.velocity, nxt.velocity))
            else:
                out.append(cur)
                cur = nxt
        out.append(cur)
    out.sort(key=lambda e: (e.onset, e.midi))
    return out


def _octave_suppression(events: list[NoteEvent]) -> tuple[list[NoteEvent], int]:
    """Bass only: drop E if F = E−12 overlaps >= 70 % of E and E is weaker."""
    dropped = 0
    kept: list[NoteEvent] = []
    for e in events:
        ghost_of = None
        for f in events:
            if f is e or f.midi != e.midi - 12:
                continue
            overlap = min(e.offset, f.offset) - max(e.onset, f.onset)
            dur = f.offset - f.onset  # fraction of the lower note F covered by E
            if dur > 0 and overlap / dur >= _OCTAVE_OVERLAP and e.velocity < f.velocity:
                ghost_of = f
                break
        if ghost_of is not None:
            dropped += 1
        else:
            kept.append(e)
    return kept, dropped


def _resolve_tuning(instrument: str, tuning: str | tuple[int, ...]) -> tuple[int, ...]:
    if isinstance(tuning, str):
        return tuple(TUNINGS[instrument][tuning])
    return tuple(tuning)


def run(events: list[NoteEvent], instrument: str, tuning: str | tuple[int, ...],
        max_fret: int, capo: int, auto_tuning: bool, params: TranscribeParams,
        strict: bool = False) -> CleanResult:
    """order: merge → min-duration → octave suppression → range (D-007)."""
    warnings: list[str] = []
    merged = _merge(list(events))

    min_len = params.minimum_note_length_ms / 1000.0
    survivors = [e for e in merged if e.offset - e.onset >= min_len]

    dropped = 0
    range_dropped = 0
    if instrument == "bass":
        survivors, oct_dropped = _octave_suppression(survivors)
        dropped += oct_dropped  # counted in `dropped`, not in the range fraction

    n = len(survivors)
    cur_tuning = _resolve_tuning(instrument, tuning)
    low = min(cur_tuning) + capo
    high = max(cur_tuning) + max_fret

    out_of_range = [e for e in survivors if e.midi < low or e.midi > high]

    if out_of_range and auto_tuning:
        lowest = min(e.midi for e in out_of_range)
        if 1 <= min(cur_tuning) - lowest <= 2:
            for name in AUTO_TUNING_ORDER:
                cand = tuple(TUNINGS[instrument][name])
                cand_low = min(cand) + capo
                cand_high = max(cand) + max_fret
                if all(cand_low <= e.midi <= cand_high for e in out_of_range):
                    cur_tuning = cand
                    low, high = cand_low, cand_high
                    out_of_range = []
                    break

    if out_of_range:
        bad = {id(e) for e in out_of_range}
        survivors = [e for e in survivors if id(e) not in bad]
        dropped += len(out_of_range)
        range_dropped = len(out_of_range)

    dropped_fraction = (range_dropped / n) if n else 0.0
    pct_int = range_dropped * 100
    if strict and pct_int > n:
        raise RangeError(
            f"{range_dropped}/{n} notes dropped ({dropped_fraction:.1%}) exceeds 1 % with --strict")
    if pct_int > 10 * n:
        raise RangeError(
            f"{range_dropped}/{n} notes dropped ({dropped_fraction:.1%}) exceeds 10 %")
    if pct_int > 5 * n:
        warnings.append(f"{range_dropped}/{n} notes dropped ({dropped_fraction:.1%})")

    return CleanResult(events=survivors, tuning=cur_tuning, dropped=dropped,
                       dropped_fraction=dropped_fraction, warnings=warnings)
