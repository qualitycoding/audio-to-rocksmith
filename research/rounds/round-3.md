# Research rounds 3–5 — plan step S-001, 2026-09-24

Run by the plan author (Claude, same context), **not** by a fresh-context agent → logged as DEV-001 in DEVIATIONS.md;
the independent adversarial review happens in S-002.

## Round 3 — S-001 actions 1–3
1. Datasets (S8). GuitarSet v1.1.0: CC BY 4.0, 360 = 6 × 60, md5s recorded; two player-04 excerpts are mis-timed
   (issue #5) → excluded from tuning. Slakh2100-redux: CC BY 4.0, test split 151 tracks, but only as one 104.3 GB
   tarball → stream-extract plan. C-020, C-021 verified; C-032 new.
2. Schema (S9). `tests/schema/instrumental.xsd` generated from writer vocabulary + fixture survey: 10/10 fixtures valid,
   8/8 corruptions rejected. Caught my own error: three invented attributes removed after grepping the source. C-008 verified.
3. Integration metadata. `Integration_Test.rs2dlc` copied to `tests/fixtures/rsnet/integration_project.json`
   (sha256 45d67a6a…). The committed reference `test_p.psarc` was built from it by **DLC Builder v0.2.2 in 2021 with DD**
   (C-030) → T-074 narrowed to key sets + project-derived values; T-066 and T-073 re-targeted at that package's BNK and
   XBlock, because `test.bnk`/`test.xblock` are read-only fixtures in the reference tests (their generation inputs are unknown).

## Round 4 — adversarial pass on load-bearing claims
- C-017 (beat_track usable as ebeat grid): **refuted** on synthetic fixtures (S10: ~26 ms lag, missed first beat).
- Round-3 fix (global tempo fit + onset snap) passes steady tempo but **fails at ±2 % drift** (drift.py);
  D-006's IBI-CV warning would not fire (CV 0.013/0.025 < 0.08).
- Strategy D (local onset snap + gap fill + end extrapolation) passes all five fixtures → C-031; D-006 rewritten.
- Other load-bearing claims re-examined without new findings: C-001/C-002/C-022/C-023 (bit-exact, independent reader),
  C-011/C-012 (reproduced in the locked env), C-005/C-006 (reproduced).

## Round 5 — termination check
Re-ran S3, S5, S9, S10: identical outputs (S3 differs only in wall-clock seconds). No new load-bearing claims, no
downgrades, no open contradictions → research loop terminates (5 rounds; protocol max 6).
Remaining below corroborated: C-028 (flat DD accepted by the game) — only testable at G-002.
