"""a2rs.transcribe — basic-pitch wrapper (D-002, D-005, S-012).

Audio is written to a temp 22.05 kHz mono WAV; the frequency range is derived
at runtime from the tuning (lowest open string − 2 semitones … highest open
string + max_fret + 2 semitones, capo-adjusted) so detections above the
playable range never reach the mapper. `model_output` is cached as `.npz`
(D-002) keyed by content hash so a re-run skips inference.
"""

from __future__ import annotations

import hashlib
import tempfile
from pathlib import Path

import numpy as np

from .types import NoteEvent, TranscribeParams, Tuning

_SR = 22050


def _freq_range(tuning: Tuning, max_fret: int, capo: int) -> tuple[float, float]:
    low_midi = min(tuning) + capo - 2
    high_midi = max(tuning) + max_fret + 2
    return 440.0 * 2 ** ((low_midi - 69) / 12), 440.0 * 2 ** ((high_midi - 69) / 12)


def run(
    audio: np.ndarray,
    sr: int,
    instrument: str,
    tuning: Tuning,
    max_fret: int,
    capo: int,
    params: TranscribeParams,
    cache_dir: Path,
) -> list[NoteEvent]:
    """(audio, sr, instrument, tuning, max_fret, capo, params, cache_dir) -> list[NoteEvent] (D-002)."""
    import soundfile as sf

    cache_dir = Path(cache_dir)
    cache_dir.mkdir(parents=True, exist_ok=True)
    digest = hashlib.sha256(audio.tobytes()).hexdigest()
    npz_path = cache_dir / f"model_output_{digest[:16]}.npz"

    fmin, fmax = _freq_range(tuple(tuning), max_fret, capo)

    if sr != _SR:
        import librosa

        audio = librosa.resample(audio, orig_sr=sr, target_sr=_SR)
    with tempfile.TemporaryDirectory() as td:
        wav = Path(td) / "stem.wav"
        sf.write(str(wav), audio, _SR)
        from basic_pitch.inference import predict

        model_output, _, note_events = predict(
            str(wav),
            onset_threshold=params.onset_threshold,
            frame_threshold=params.frame_threshold,
            minimum_note_length=params.minimum_note_length_ms,
            minimum_frequency=fmin,
            maximum_frequency=fmax,
            multiple_pitch_bends=params.multiple_pitch_bends,
            melodia_trick=params.melodia_trick,
        )
    # cache for the S-010 grid re-thresholding (D-012); keyed by content hash
    np.savez(npz_path, **{k: np.asarray(v) for k, v in model_output.items()})

    return [
        NoteEvent(
            onset=float(start),
            offset=float(end),
            midi=int(round(pitch)),
            velocity=float(np.clip(amplitude, 0.0, 1.0)),
            # basic-pitch returns bend bins in units of 1/3 semitone
            # (note_creation.py get_pitch_bends: "this is in units of 1/3 semitones");
            # NoteEvent.bend_cents is cents.
            bend_cents=tuple(float(b) * (100.0 / 3.0) for b in (bends or [])),
        )
        for start, end, pitch, amplitude, bends in note_events
    ]
