# FROZEN — see tests/FROZEN_MANIFEST.sha256 — do not edit (Test Challenge Rule)
"""Deterministic test fixture generator (SPEC.md; seed 0; D-023 item 4).

Audio is rendered at test time into a tmp dir — nothing here is committed.
Committed small non-audio fixtures (events_raw.json, t023_thresholds.json,
fixture_facts.json, loudness.json) are produced/verified by this generator's
sibling scripts and hashed separately.

Synthesis: Karplus-Strong plucked string (S3 spike method), mono float32,
22050 Hz unless a test asks otherwise.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

SEED = 0
SR = 22050

# E-minor pentatonic inside the tuning-E range of each instrument (D-026 item 1).
_PENTATONIC = {
    "guitar": [40, 43, 45, 47, 50, 52, 55, 57, 59, 62],
    "bass": [28, 31, 33, 35, 38, 40, 43, 45, 47, 50],
}

NOTE_LENGTH = 0.4
NOTE_VELOCITY = 0.6


def t023_notes(instrument: str) -> list[dict]:
    """T-023 contract (D-028 item 14): 72 monophonic notes, onsets 4.0..39.5 s
    on the 0.5 s grid, length 0.4 s, velocity 0.6, E-minor pentatonic, seed 0."""
    rng = np.random.default_rng(SEED)
    pitches = _PENTATONIC[instrument]
    notes = []
    for i in range(72):
        onset = 4.0 + 0.5 * i
        notes.append(
            {
                "onset": round(onset, 6),
                "offset": round(onset + NOTE_LENGTH, 6),
                "midi": int(pitches[int(rng.integers(0, len(pitches)))]),
                "velocity": NOTE_VELOCITY,
                "bend_cents": [],
            }
        )
    return notes


def t025_events() -> list[dict]:
    """T-025 committed events_raw.json (D-028 item 14): 73 notes 4.0..40.0 s,
    last end 40.4 s (before the 42.48 s WEM)."""
    notes = t023_notes("guitar")
    last = dict(notes[-1], onset=40.0, offset=40.4)
    return notes + [last]


def _karplus_strong(midi: int, n_samples: int, velocity: float, rng: np.random.Generator, sr: int) -> np.ndarray:
    freq = 440.0 * 2.0 ** ((midi - 69) / 12.0)
    n = max(2, int(round(sr / freq)))
    buf = rng.uniform(-1.0, 1.0, n) * velocity
    out = np.empty(n_samples, dtype=np.float64)
    for i in range(n_samples):
        out[i] = buf[i % n]
        a, b = buf[(i - 1) % n], buf[i % n]
        buf[i % n] = 0.996 * 0.5 * (a + b)
    return out


def render_notes(notes: list[dict], duration_s: float, sr: int = SR) -> np.ndarray:
    """Mix Karplus-Strong notes into a mono buffer (original SR = sr)."""
    n_samples = int(round(duration_s * sr))
    mix = np.zeros(n_samples, dtype=np.float64)
    rng = np.random.default_rng(SEED)
    for note in notes:
        on = int(round(note["onset"] * sr))
        off = min(int(round(note["offset"] * sr)), n_samples)
        if off <= on:
            continue
        tone = _karplus_strong(int(note["midi"]), off - on, float(note["velocity"]), rng, sr)
        mix[on:off] += tone
    peak = np.max(np.abs(mix)) if n_samples else 0.0
    if peak > 0:
        mix = mix / peak * 0.8
    return mix.astype(np.float32)


def write_wav(path: Path, audio: np.ndarray, sr: int = SR) -> Path:
    import soundfile as sf

    path.parent.mkdir(parents=True, exist_ok=True)
    sf.write(str(path), audio, sr, subtype="PCM_16")
    return path


def t023_wav(tmp: Path, instrument: str) -> Path:
    """20 bars at 120 bpm (40 s) of the T-023 note set."""
    return write_wav(tmp / f"t023_{instrument}.wav", render_notes(t023_notes(instrument), 40.0))


def beat_fixtures(tmp: Path) -> dict[str, Path]:
    """T-017's five fixtures: click 120, riff 120, riff 97 offset, ramps 118->122, 115->125.

    Returns {name: wav path}; ground truth grids are in beat_grids().
    """
    out = {}
    specs = {
        "click_120": (120.0, 0.0, 30.0, "click"),
        "riff_120": (120.0, 0.0, 30.0, "riff"),
        "riff_97_offset": (97.0, 0.35, 30.0, "riff"),
        "ramp_118_122": (None, 0.0, 30.0, "riff"),  # 118 -> 122 linear
        "ramp_115_125": (None, 0.0, 30.0, "riff"),  # 115 -> 125 linear
    }
    for name, (bpm, offset, dur, kind) in specs.items():
        if name == "ramp_118_122":
            beat_times = _ramp_beats(118.0, 122.0, offset, dur)
        elif name == "ramp_115_125":
            beat_times = _ramp_beats(115.0, 125.0, offset, dur)
        else:
            ibi = 60.0 / bpm
            beat_times = [offset + i * ibi for i in range(int((dur - offset) / ibi))]
        notes = (
            [{"onset": round(t, 6), "offset": round(t + 0.06, 6), "midi": 77, "velocity": 0.9, "bend_cents": []}
             for t in beat_times]
            if kind == "click"
            else [
                {
                    "onset": round(t, 6),
                    "offset": round(t + 0.22, 6),
                    "midi": 40 + [0, 3, 5, 3][i % 4],
                    "velocity": 0.7,
                    "bend_cents": [],
                }
                for i, t in enumerate(beat_times)
            ]
        )
        out[name] = write_wav(tmp / f"beats_{name}.wav", render_notes(notes, dur))
    return out


def _ramp_beats(bpm0: float, bpm1: float, offset: float, dur: float) -> list[float]:
    """Beat times with linearly drifting tempo (C-031), mid-song average."""
    mid = (bpm0 + bpm1) / 2.0
    ibi0, ibi1 = 60.0 / bpm0, 60.0 / bpm1
    n = int(dur / (60.0 / mid))
    times = []
    t = offset
    for i in range(n):
        times.append(t)
        frac = i / max(n - 1, 1)
        t += ibi0 + (ibi1 - ibi0) * frac
    return times


def beat_grids() -> dict[str, dict]:
    """Ground truth for the T-017 fixtures (first downbeat = first beat)."""
    return {
        "click_120": {"bpm": 120.0, "first_beat": 0.0},
        "riff_120": {"bpm": 120.0, "first_beat": 0.0},
        "riff_97_offset": {"bpm": 97.0, "first_beat": 0.35},
        # DEV-025a: ramps must use the exact times their audio was rendered from.
        "ramp_118_122": {"bpm": 120.0, "first_beat": 0.0, "beats": _ramp_beats(118.0, 122.0, 0.0, 30.0)},
        "ramp_115_125": {"bpm": 120.0, "first_beat": 0.0, "beats": _ramp_beats(115.0, 125.0, 0.0, 30.0)},
    }


def sparse_audio(tmp: Path) -> Path:
    """< 8 beats total (T-018 raises BeatGridError without --bpm)."""
    audio = np.zeros(2 * SR, dtype=np.float32)
    audio[int(0.5 * SR)] = 0.8
    return write_wav(tmp / "sparse.wav", audio)


def lead_in_audio(tmp: Path) -> Path:
    """T-027(a): first note at 0.2 s, 120 bpm 4/4, 8 s."""
    notes = [{"onset": 0.2 + 0.5 * i, "offset": 0.5 + 0.5 * i, "midi": 40, "velocity": 0.6, "bend_cents": []} for i in range(12)]
    return write_wav(tmp / "lead_in.wav", render_notes(notes, 8.0))


def t070_wav(tmp: Path) -> Path:
    """T-070: 240 s at 120 bpm, density 2-6 notes/s, first note at 4.0 s, seeded."""
    rng = np.random.default_rng(SEED)
    pitches = _PENTATONIC["guitar"]
    notes = []
    t = 4.0
    while t < 236.0:
        for _ in range(int(rng.integers(2, 7))):  # 2-6 notes per second
            dur = float(rng.uniform(0.1, 0.45))
            notes.append({"onset": round(t, 6), "offset": round(min(t + dur, 239.9), 6),
                          "midi": int(pitches[int(rng.integers(0, len(pitches)))]),
                          "velocity": 0.6, "bend_cents": []})
            t += 1.0 / float(rng.integers(2, 7))
        t += float(rng.uniform(0.0, 0.4))
    return write_wav(tmp / "t070_240s.wav", render_notes(notes, 240.0))


def small_audio_files(tmp: Path) -> dict[str, Path]:
    """T-001/T-002 inputs: valid wav/flac/ogg (+ stereo), and the rejected ones."""
    import soundfile as sf

    out: dict[str, Path] = {}
    rng = np.random.default_rng(SEED)
    tone = (0.5 * np.sin(2 * np.pi * 440 * np.arange(SR) / SR)).astype(np.float32)
    stereo = np.stack([tone, tone * 0.5], axis=1)
    out["wav_mono"] = write_wav(tmp / "tone.wav", tone)
    sf.write(str(tmp / "tone_stereo.wav"), stereo, SR)
    out["wav_stereo"] = tmp / "tone_stereo.wav"
    sf.write(str(tmp / "tone.flac"), tone, SR)
    out["flac"] = tmp / "tone.flac"
    sf.write(str(tmp / "tone.ogg"), tone, SR)
    out["ogg"] = tmp / "tone.ogg"
    # rejected inputs
    (tmp / "junk.mp3").write_bytes(b"ID3\x04\x00\x00\x00\x00\x00\x21" + b"\xff" * 64)
    out["mp3"] = tmp / "junk.mp3"
    (tmp / "empty.wav").write_bytes(b"")
    out["zero_byte"] = tmp / "empty.wav"
    flac = (tmp / "tone.flac").read_bytes()
    (tmp / "truncated.flac").write_bytes(flac[: len(flac) // 2])
    out["truncated_flac"] = tmp / "truncated.flac"
    write_wav(tmp / "silence.wav", np.zeros(SR, dtype=np.float32))
    out["silence"] = tmp / "silence.wav"
    (tmp / "notaudio.wav").write_bytes(b"PK\x03\x04" + b"\x00" * 256)
    out["not_audio"] = tmp / "notaudio.wav"
    # > 20 min: sparse valid WAV, nonzero low-level content
    long_path = tmp / "long.wav"
    n_frames = int(21 * 60 * 44100)
    with sf.SoundFile(str(long_path), "w", samplerate=44100, channels=1, subtype="PCM_16") as f:
        block = (0.01 * np.sin(2 * np.pi * 220 * np.arange(44100 * 60) / 44100)).astype(np.float32)
        for _ in range(21):
            f.write(block)
    out["too_long"] = long_path
    return out


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--what", required=True, choices=[
        "t023_guitar", "t023_bass", "beats", "sparse", "lead_in", "t070", "small",
    ])
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    if args.what == "t023_guitar":
        t023_wav(args.out, "guitar")
    elif args.what == "t023_bass":
        t023_wav(args.out, "bass")
    elif args.what == "beats":
        beat_fixtures(args.out)
    elif args.what == "sparse":
        sparse_audio(args.out)
    elif args.what == "lead_in":
        lead_in_audio(args.out)
    elif args.what == "t070":
        t070_wav(args.out)
    elif args.what == "small":
        small_audio_files(args.out)
    print(json.dumps({"out": str(args.out), "what": args.what, "seed": SEED}))


if __name__ == "__main__":
    main()
