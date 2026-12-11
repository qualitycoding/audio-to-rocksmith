# Spike S14 — T-023 thresholds upper bound (S-003, D-026 item 1, D-025 item 3)

`run.py` renders the exact `make_fixtures.py` T-023 note sets (guitar and bass,
seed 0), runs `basic_pitch.inference.predict` with the D-005 defaults
(onset 0.5, frame 0.3, min length 58/80 ms, melodia_trick, multiple_pitch_bends),
and scores `(onset, midi)` with `mir_eval.transcription.match_notes`
(50 ms, 50 cents, `offset_ratio=None`).

## Result (2026-12-11, Linux x86-64, TensorFlow backend, OMP_NUM_THREADS=4)

| instrument | ref notes | est notes | matches | U (F1) | threshold = min(cap, floor(U-0.10, 0.01)) |
|---|---|---|---|---|---|
| guitar | 72 | 80 | 71 | 0.8944 | 0.79 (cap 0.90) |
| bass | 72 | 108 | 71 | 0.7889 | 0.68 (cap 0.85) |

The bass upper bound is dominated by over-detection (108 estimates for 72 notes;
recall 0.986, precision 0.657), consistent with spike S3's bass precision of 0.667
on synthetic audio. The Karplus-Strong fixtures ring into subsequent notes.

`U_bass = 0.7889 < 0.80` — per D-026 item 1 this triggers the S-003 BLOCKED gate
(human decision); see DEVIATIONS.md. Output written to
`tests/fixtures/generated/t023_thresholds.json` in the measured form
(`{guitar, bass, U_guitar, U_bass}`) so the freeze can proceed unchanged if the
human accepts the thresholds.
