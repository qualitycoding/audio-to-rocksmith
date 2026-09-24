# S10 — beat grid for T-017 (C-017), 2026-09-24

Fixtures (seed 0, 22.05 kHz, 30 s): click 120 BPM; plucked riff 120 BPM (beats + softer off-beats); riff 97 BPM
starting at 0.37 s; riffs with tempo ramping 118→122 and 115→125 BPM. Metric: for each true beat, distance to the
nearest estimated beat; T-017 needs every beat within 20 ms.

| Strategy | click | riff 120 | riff 97 | ramp ±1.7 % | ramp ±4 % |
|---|---|---|---|---|---|
| A raw `beat_track` (run.py) | 0.78 / 511 ms | 0.12 / 36 ms | 0.00 / 591 ms | 0.93 / 21 ms | 0.95 / 21 ms |
| B global constant-tempo fit + onset snap (refine.py) | 1.00 / 17 | 1.00 / 9 | 1.00 / 13 | 0.78 / 90 | 0.26 / 204 |
| C raw beats snapped to onsets, gaps filled | 0.98 / 505 | 1.00 / 9 | 0.98 / 609 | 1.00 / 8 | 1.00 / 8 |
| **D = C + end extrapolation (compare.py)** | **1.00 / 7.5** | **1.00 / 9** | **1.00 / 13** | **1.00 / 8** | **1.00 / 8** |

(cells: fraction of beats within 20 ms / max error)

Findings
- C-017 as written ("beat_track is usable as an ebeat grid") fails T-017: raw beats lag onsets by ~26 ms and the
  first beat is often missed → downgraded.
- A global fit (round 3's fix) breaks as soon as tempo drifts ±2 % (round 4, drift.py). D-006's "CV > 0.08 → unsteady"
  warning would not have fired (measured CV 0.013 and 0.025).
- Strategy D meets T-017 on all five fixtures → new claim C-031 (synthetic fixtures only). Real-audio beat accuracy
  is added as a report-only metric on GuitarSet's beat annotations (D-012).
- Round 5: all spikes re-run; S10, S9, S5 byte-identical, S3 identical except wall-clock seconds.
