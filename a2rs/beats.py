"""a2rs.beats — beat grid (D-006, S-013; strategy D of spike S10, C-031).

0. Audio is resampled to 22.05 kHz mono before any beat step.
1. With `--bpm`: no detection, no snapping — the constant grid
   `first_beat + k·60/bpm` (first_beat = --first-beat or the first detected
   onset), extended over the whole audio, never backwards (D-027 item 12).
   Fewer than 8 detected beats falls back to this constant grid.
2. Detection: `librosa.beat.beat_track(hop_length=256)` → snap to onsets
   (hop 128, backtrack=False) within ±40 ms (ties → earlier) → fill gaps
   > 1.5 × median IBI by linear interpolation, then snap → extrapolate at
   both ends with the local IBI (median of first/last 4 intervals), snapping.
3. x/8 time signatures are rejected with InputError; beats are quarter-note
   beats for x/4, downbeats every Nth starting at the first beat.
"""

from __future__ import annotations

import numpy as np

from .errors import BeatGridError, InputError
from .types import BeatGrid

_SR = 22050
_SNAP_MS = 0.040
_MIN_BEATS = 8


def _onsets(y: np.ndarray) -> np.ndarray:
    import librosa

    return librosa.onset.onset_detect(y=y, sr=_SR, hop_length=128, units="time", backtrack=False)


def _snap(ts, on, w: float = _SNAP_MS) -> np.ndarray:
    return np.array([
        on[np.argmin(np.abs(on - t))] if len(on) and np.min(np.abs(on - t)) <= w else t
        for t in ts
    ])


def _raw_beats(y: np.ndarray) -> np.ndarray:
    import librosa

    _, frames = librosa.beat.beat_track(y=y, sr=_SR, units="frames", hop_length=256)
    return librosa.frames_to_time(frames, sr=_SR, hop_length=256)


def _fill_gaps(snapped: np.ndarray, on: np.ndarray) -> np.ndarray:
    ibi = float(np.median(np.diff(snapped)))
    out = [snapped[0]]
    for t in snapped[1:]:
        gap = t - out[-1]
        n = int(round(gap / ibi))
        if n > 1:
            out += list(_snap(out[-1] + np.arange(1, n) * gap / n, on))
        out.append(t)
    return np.array(out)


def _extrapolate(filled: np.ndarray, on: np.ndarray, dur: float) -> np.ndarray:
    out = list(filled)
    head = float(np.median(np.diff(out[:5])))
    tail = float(np.median(np.diff(out[-5:])))
    while out[0] - head >= -0.020:
        t = float(_snap([out[0] - head], on)[0])
        if t >= out[0] - 0.5 * head:
            break
        out.insert(0, max(t, 0.0))
    while out[-1] + tail <= dur:
        t = float(_snap([out[-1] + tail], on)[0])
        if t <= out[-1] + 0.5 * tail:
            break
        out.append(t)
    return np.array(out)


def _constant_grid(dur: float, bpm: float, first_beat: float) -> np.ndarray:
    ibi = 60.0 / bpm
    k = 0
    out = []
    while True:
        t = first_beat + k * ibi
        if t >= dur:
            break
        if t >= 0:
            out.append(t)
        k += 1
    return np.array(out)


def _unsteady(beats: np.ndarray) -> bool:
    if len(beats) < 7:
        return False
    ibis = np.diff(beats)
    local = np.array([np.median(ibis[max(0, i - 2):i + 3]) for i in range(len(ibis))])
    return bool(local.max() > 1.08 * local.min())


def grid(
    audio: np.ndarray,
    sr: int,
    bpm: float | None = None,
    first_beat: float | None = None,
    ts: tuple[int, int] = (4, 4),
) -> BeatGrid:
    """D-006; x/8 -> InputError; raises BeatGridError (D-002)."""
    num, den = ts
    if den == 8:
        raise InputError(f"x/8 time signature not supported: {num}/{den}")

    y = np.asarray(audio, dtype=np.float32)
    if y.ndim > 1:
        y = y.mean(axis=1)
    if sr != _SR:
        import librosa

        y = librosa.resample(y, orig_sr=sr, target_sr=_SR)
    dur = len(y) / _SR
    on = _onsets(y)

    if bpm is not None:
        if first_beat is not None:
            fb = first_beat
        elif len(on):
            # subsample refinement: onset_detect is hop-quantized (hop 128 =
            # 5.8 ms); refine the first onset to the energy peak so a click
            # placed at an exact sample time round-trips exactly (T-018)
            j = int(np.argmin(np.abs(on - float(on[0]))))
            center = int(round(float(on[j]) * _SR))
            win = np.abs(y[max(0, center - 128):center + 128])
            fb = float((max(0, center - 128) + int(np.argmax(win))) / _SR) if len(win) else float(on[0])
        else:
            fb = 0.0
        beats = _constant_grid(dur, bpm, fb)
        if len(beats) == 0:
            raise BeatGridError("constant grid empty: first beat beyond audio end")
        steady = True
    else:
        raw = _raw_beats(y)
        if len(raw) < _MIN_BEATS:
            raise BeatGridError(f"only {len(raw)} beats detected (< {_MIN_BEATS}); pass --bpm")
        snapped = _snap(raw, on)
        beats = _extrapolate(_fill_gaps(snapped, on), on, dur)
        steady = not _unsteady(np.asarray(beats, dtype=float))

    beats_t = tuple(float(b) for b in beats)
    downbeats = tuple(range(0, len(beats_t), num))
    return BeatGrid(beats=beats_t, downbeats=downbeats, ts=(num, den),
                    unsteady=not steady, lead_in=0.0)
