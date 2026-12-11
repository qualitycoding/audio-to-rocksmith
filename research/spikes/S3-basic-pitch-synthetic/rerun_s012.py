"""Spike S3 re-run for S-012 (R-132): re-score the synthetic plucked-string cases
with the D-007 bass octave suppression applied, recording velocities and overlaps
of the +12 ghost candidates.

Gate (D-007): if suppression lowers bass F1 by more than 0.02, S-012 is BLOCKED.
Mirrors run.py's deterministic render (seed 0, same KS synth, same cases).
"""
import json
import os
import sys
import time
from pathlib import Path

import mir_eval
import numpy as np
import soundfile as sf
from basic_pitch.inference import predict

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from a2rs import clean  # noqa: E402
from a2rs.types import TranscribeParams  # noqa: E402

SR = 44100
rng = np.random.default_rng(0)
OUT = os.path.dirname(os.path.abspath(__file__))


def ks(freq, dur, sr=SR, decay=0.996):
    n = int(dur * sr)
    p = int(round(sr / freq))
    buf = rng.uniform(-1, 1, p)
    out = np.empty(n)
    for i in range(n):
        out[i] = buf[i % p]
        buf[i % p] = decay * 0.5 * (buf[i % p] + buf[(i + 1) % p])
    return out


def render(notes, total):
    y = np.zeros(int(total * SR))
    for on, off, midi in notes:
        s = ks(440 * 2 ** ((midi - 69) / 12), off - on)
        i = int(on * SR)
        y[i:i + len(s)] += 0.3 * s
    return y / max(1e-9, np.abs(y).max()) * 0.8


def score(notes, events):
    ref_i = np.array([[a, b] for a, b, _ in notes])
    ref_p = np.array([440 * 2 ** ((m - 69) / 12) for *_, m in notes])
    est_i = np.array([[e[0], e[1]] for e in events]) if events else np.zeros((0, 2))
    est_p = np.array([440 * 2 ** ((e[2] - 69) / 12) for e in events]) if events else np.zeros(0)
    p, r, f, _ = mir_eval.transcription.precision_recall_f1_overlap(
        ref_i, ref_p, est_i, est_p, onset_tolerance=0.05, pitch_tolerance=50.0, offset_ratio=None)
    return p, r, f


cases = {
    "guitar": ([(0.5 * k, 0.5 * k + 0.45, m) for k, m in enumerate([40, 45, 50, 55, 59, 64, 52, 57])]
               + [(4.0, 5.0, m) for m in (40, 47, 52, 56)], 5.5, 70, 1400),
    "bass": ([(0.5 * k, 0.5 * k + 0.45, m) for k, m in enumerate([28, 33, 38, 43, 31, 36, 40, 45])], 4.5, 35, 450),
}

report = {"python": sys.version.split()[0], "seed": 0, "octave_rule": "D-007: drop E if F=E-12 covers >=70% of F and E weaker"}
for name, (notes, total, fmin, fmax) in cases.items():
    wav = os.path.join(OUT, f"{name}_s012.wav")
    sf.write(wav, render(notes, total), SR)
    t0 = time.time()
    _, _, events = predict(wav, minimum_frequency=fmin, maximum_frequency=fmax)
    dt = time.time() - t0
    os.remove(wav)

    raw = score(notes, events)

    # ghost-candidate table: every estimated E with an estimated F = E-12
    ghosts = []
    for e in events:
        for f_ in events:
            if f_[2] == e[2] - 12:
                overlap = min(e[1], f_[1]) - max(e[0], f_[0])
                frac = overlap / (f_[1] - f_[0]) if f_[1] > f_[0] else 0.0
                ghosts.append({"e_midi": int(e[2]), "f_midi": int(f_[2]),
                               "e_vel": round(float(e[3]), 4), "f_vel": round(float(f_[3]), 4),
                               "overlap_frac_of_f": round(float(frac), 4),
                               "suppressed": bool(frac >= 0.70 and e[3] < f_[3])})

    if name == "bass":
        from a2rs.types import NoteEvent
        ev = [NoteEvent(onset=float(e[0]), offset=float(e[1]), midi=int(round(e[2])),
                        velocity=float(np.clip(e[3], 0.0, 1.0))) for e in events]
        res = clean.run(ev, "bass", (28, 33, 38, 43), 22, 0, False,
                        TranscribeParams(onset_threshold=0.5, frame_threshold=0.3, minimum_note_length_ms=80))
        kept = [(e.onset, e.offset, e.midi) for e in res.events]
        suppressed_i = np.array([[a, b] for a, b, _ in kept]) if kept else np.zeros((0, 2))
        suppressed_p = np.array([440 * 2 ** ((m - 69) / 12) for *_, m in kept]) if kept else np.zeros(0)
        p2, r2, f2, _ = mir_eval.transcription.precision_recall_f1_overlap(
            np.array([[a, b] for a, b, _ in notes]),
            np.array([440 * 2 ** ((m - 69) / 12) for *_, m in notes]),
            suppressed_i, suppressed_p, onset_tolerance=0.05, pitch_tolerance=50.0, offset_ratio=None)
        report[name] = {"raw_f1": round(raw[2], 4), "suppressed_f1": round(f2, 4),
                        "f1_delta": round(f2 - raw[2], 4),
                        "raw_est_notes": len(events), "suppressed_est_notes": len(kept),
                        "ghost_candidates": ghosts, "seconds": round(dt, 2)}
    else:
        report[name] = {"raw_f1": round(raw[2], 4), "raw_est_notes": len(events),
                        "ghost_candidates": ghosts, "seconds": round(dt, 2)}

out = os.path.join(OUT, "result_s012.json")
json.dump(report, open(out, "w"), indent=1)
print(json.dumps(report, indent=1))
bass = report["bass"]
print(f"\nR-132 gate: bass F1 delta = {bass['f1_delta']} (BLOCKED if < -0.02)")
