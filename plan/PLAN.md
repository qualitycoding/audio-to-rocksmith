# PLAN — audio-to-rocksmith (v3: pure Python, no .NET)

**Status: IN PROGRESS — S-002 amendments. G-000 re-decided 2026-12-03 (plan/GATE_LOG.md): oracles generated once with dev-only .NET; find a guitar dataset outside basic-pitch's training data. The text below records why S-002 blocked.**

S-002 ran with three fresh-context reviewers (pre-mortem, cold read, mechanical check; reports in
premortem/round-2-independent.md, plan/COLD_READ.md, plan/MECHANICAL_CHECK.md). Result: 2 Critical and 14 High risks,
78 cold-read items (6 blocking), 8 mechanical failures. Some of these cannot be fixed by an agent because they change
what was accepted at G-000:

1. **Packaging oracle (R-101, R-134, R-144).** The XML/SNG pair that A-003 relied on is not a conversion pair (C-029
   refuted), and BNK/PSARC byte-identity is impossible (random IDs). No exact oracle exists without running .NET once.
   Options: (a) generate oracle fixtures once with Rocksmith2014.NET on a developer machine and commit them (dev-only
   .NET use; runtime stays pure Python); (b) accept weaker structural oracles (RSTK-built package + SNG→XML→SNG round
   trip) and rely on G-002; (c) return to the v2 .NET packaging design.
2. **Guitar accuracy evidence (R-106, R-107, R-137).** basic-pitch was trained on ~90 % of GuitarSet (C-033), so the
   planned held-out F1 is not an honest SC-4 measurement. Options: (a) find a guitar dataset outside basic-pitch's
   training data (licence and size to be researched); (b) keep GuitarSet but report it as an in-training upper bound and
   make SC-4 rest on G-002 play-testing; (c) fine-tune or swap the transcription model (larger scope).
3. **Re-confirm G-000** with the corrected premises above (R-144).

Everything else found (step order, fixtures list, undefined interfaces, exit codes, phrase layout, anchors, DLC-key
collisions, Wwise 2024+, etc.) is agent-fixable and will be applied once these are decided.

- Active profiles: software, computational
- Claims: see research/claims.json (counts in .checkpoints/state.json)
- Tests specified: 47 (unit 16, integration 7, package/oracle 12, operational/security/perf 8, benchmark 4 — T-068 runs as a CI job, not pytest) — not yet frozen
- Steps: 23 · Gates: 3 (G-000, G-001, G-002)
- Risks: premortem/RISK_REGISTER.md (author rounds only; independent rounds are S-002)

See plan/REVIEW.md for the v1→v2→v3 change log.

## Step list at a glance
- S-000 Human scope acceptance (Fable (Mythos)) ← none → **G-000**
- S-001 Complete research (round 3+) (Opus) ← S-000
- S-002 Independent pre-mortem and cold read (Opus) ← S-001
- S-003 Oracle fixtures, stubs, tests, red run, freeze (Opus) ← S-002
- S-004 Environment locks for all host OSes (Sonnet) ← S-003
- S-010 Offline benchmark and parameter tuning (Opus) ← S-003, S-011 → **G-001**
- S-011 Audio input, provenance, CLI shell (Sonnet) ← S-003
- S-012 Transcription + cleaning (Sonnet) ← S-011
- S-013 Beat grid (Sonnet) ← S-011
- S-014 Chord grouping (Haiku) ← S-012
- S-016 Fret mapping (Viterbi) (Opus) ← S-014
- S-017 Arrangement XML + validator (Opus) ← S-013, S-016, S-001
- S-018 Pipeline integration (Sonnet) ← S-017
- S-019 Resume and review mode (Sonnet) ← S-018
- S-020 Vendor the PSARC/SNG layer (Sonnet) ← S-003
- S-021 Port the SNG converter (Opus) ← S-020, S-017
- S-022 Port the package assets (Opus) ← S-020, S-021
- S-023 Wwise driver on real hosts (Sonnet) ← S-022
- S-024 Package verification (Sonnet) ← S-022
- S-030 End-to-end packages (Sonnet) ← S-019, S-023, S-024
- S-031 In-game acceptance (Fable (Mythos)) ← S-030 → **G-002**
- S-032 Performance, security, docs (Sonnet) ← S-030
- S-033 Release candidate (Haiku) ← S-031, S-032

## Steps

### S-000 Human scope acceptance
- Tier: Fable (Mythos)
- Profile: All
- Depends on: none
- Inputs: plan/REVIEW.md, plan/ASSUMPTIONS.md
- Actions:
  1. Present REVIEW.md (v3 section first) and A-003, A-010, A-013, A-015 to the human.
  2. Record the answer verbatim in plan/GATE_LOG.md.
- Outputs: plan/GATE_LOG.md
- Evidence produced: none
- Done when: GATE_LOG.md contains a G-000 entry
- Checkpoint: gates.G-000 = answer
- On failure: If `stop`: halt. If `proceed-with-changes`: amend ASSUMPTIONS/DECISIONS, re-run S-002.
- Gate: G-000
- Relevant decisions/claims: A-003, A-010, A-013, A-015

### S-001 Complete research (round 3+)
- Tier: Opus
- Profile: All
- Depends on: S-000
- Inputs: research/*
- Actions:
  1. Open the GuitarSet and Slakh2100 Zenodo records; verify C-020, C-021 (licence, splits, file layout); record in SOURCES.md.
  2. Read the Rocksmith2014.XML InstrumentalArrangement types (F# source, pinned commit — reading only, no .NET needed); write `tests/schema/instrumental.xsd`; validate all Rocksmith2014.NET instrumental XML fixtures against it; upgrade C-008.
  3. Read the Rocksmith2014.NET integration-test source to extract the project metadata (DLC key, names, IDs, volumes) that produced `IntegrationTests/psarc/test_p.psarc`; write it to `tests/fixtures/rsnet/integration_project.json` (input for T-074).
  4. Adversarial pass (fresh-context Opus) on every load-bearing claim; log research/rounds/round-3.md. Further rounds per termination rule (≥3 rounds total, stop on a clean round, max 6).
- Outputs: research/rounds/round-3.md (+4..), research/claims.json, tests/schema/instrumental.xsd, tests/fixtures/rsnet/integration_project.json
- Evidence produced: C-008, C-020, C-021 upgraded
- Done when: No load-bearing claim below corroborated except C-017 and C-028 (verified at T-017 / G-002)
- Checkpoint: research.rounds = N
- On failure: Dataset licence forbids evaluation use → substitute, log in DEVIATIONS.md; none available → BLOCKED.md. Integration metadata not recoverable → drop T-074, keep T-061/T-063, log.
- Gate: none
- Relevant decisions/claims: C-008, C-020, C-021

### S-002 Independent pre-mortem and cold read
- Tier: Opus
- Profile: All
- Depends on: S-001
- Inputs: whole branch
- Actions:
  1. A fresh Opus agent (not the author) runs Phase 4 rounds starting from premortem/round-1.md until 0 Critical/High remain (max 5).
  2. A fresh Sonnet agent dry-runs HANDOFF.md + PLAN.md and lists every question; a Haiku agent checks that every referenced path/ID exists or is created earlier. Amend; repeat until a pass returns zero items (max 5).
- Outputs: premortem/round-N.md, premortem/RISK_REGISTER.md, plan/COLD_READ.md
- Evidence produced: none
- Done when: RISK_REGISTER has 0 open Critical/High; last COLD_READ pass = 0 items
- Checkpoint: premortem.rounds, coldread.passes
- On failure: Non-convergence → status BLOCKED, escalate with options
- Gate: none
- Relevant decisions/claims: —

### S-003 Oracle fixtures, stubs, tests, red run, freeze
- Tier: Opus
- Profile: software, computational
- Depends on: S-002
- Inputs: plan/DECISIONS.md, tests/SPEC.md, research/spikes/S5-pyrocksmith-real-fixtures/oracle_fixture_sha256.txt
- Actions:
  1. Copy the oracle fixtures listed in the S5 hash file from Rocksmith2014.NET @ b87c9a3 into `tests/fixtures/rsnet/` with Rocksmith2014.NET's LICENSE; `sha256sum -c` against the S5 list must pass.
  2. Create `a2rs/` with every interface in DECISIONS.md raising NotImplementedError (the vendored library itself is added in S-020, so its tests fail red here).
  3. Write `tests/fixtures/make_fixtures.py` (seed 0) and every test in tests/SPEC.md; write `tests/expected/psarc_entries.json` from the S5 IntegrationTests listing (minus vocal/lyric entries) for T-061.
  4. `pytest -q` → every test fails (NotImplementedError / ImportError of the vendored module), zero collection errors.
  5. `sha256sum` all test files, fixtures, schema and expected files into `tests/FROZEN_MANIFEST.sha256`; add FROZEN headers; add `.github/workflows/freeze.yml` running `sha256sum -c`.
- Outputs: tests/fixtures/rsnet/**, a2rs/** (stubs), tests/**, .github/workflows/freeze.yml
- Evidence produced: T-001..T-074 (red; T-068 is a CI job)
- Done when: `pytest -q` exit≠0 with 0 collection errors; `sha256sum -c tests/FROZEN_MANIFEST.sha256` OK
- Checkpoint: freeze.hash = manifest sha
- On failure: If a test cannot be made to fail cleanly: fix the test before freezing. After the freeze: Test Challenge Rule (R8).
- Gate: none
- Relevant decisions/claims: C-029

### S-004 Environment locks for all host OSes
- Tier: Sonnet
- Profile: software
- Depends on: S-003
- Inputs: requirements.lock
- Actions:
  1. Add pyloudnorm to the runtime lock; add pytest, pytest-timeout, hypothesis, pip-audit, matplotlib to requirements-dev.lock.
  2. Regenerate the lock on Windows and macOS runners with `uv pip compile` for Python 3.11 → requirements-{win,mac}.lock.
  3. CI matrix (ubuntu, windows, macos) installs and imports basic_pitch, construct, cryptography, PIL.
- Outputs: requirements*.lock, .github/workflows/ci.yml
- Evidence produced: none
- Done when: CI import job green on all three OSes
- Checkpoint: env.locks
- On failure: macOS resolving tensorflow-macos: accept if the import and T-023 pass; otherwise document macOS unsupported (DEVIATIONS.md)
- Gate: none
- Relevant decisions/claims: C-011, C-012

### S-010 Offline benchmark and parameter tuning
- Tier: Opus
- Profile: computational
- Depends on: S-003, S-011
- Inputs: datasets (outside repo), a2rs.transcribe
- Actions:
  1. Implement `scripts/benchmark.py` per D-012.
  2. Tune the D-005 params on the tuning split only (grid ≤ 48 configs); write a2rs/params.json with the tuning log.
  3. Evaluate the held-out split once. Write results/benchmark.json.
- Outputs: scripts/benchmark.py, a2rs/params.json, results/benchmark.json
- Evidence produced: T-040..T-043; SC-4 value
- Done when: T-040..T-043 pass
- Checkpoint: benchmark.done, F1 values
- On failure: Compute over the 10 h budget → reduce the grid to 12 configs, log
- Gate: G-001
- Relevant decisions/claims: D-005, D-012, R4–R6

### S-011 Audio input, provenance, CLI shell
- Tier: Sonnet
- Profile: software
- Depends on: S-003
- Inputs: a2rs/audio.py, a2rs/cli.py
- Actions:
  1. Implement audio.load with soundfile; validation per T-002.
  2. Implement provenance (D-014) and CLI parsing (D-011) with exit codes.
- Outputs: a2rs/audio.py, a2rs/provenance.py, a2rs/cli.py
- Evidence produced: T-001, T-002, T-003, T-072
- Done when: those tests green
- Checkpoint: step.S-011
- On failure: Retry once; then BLOCKED.md
- Gate: none
- Relevant decisions/claims: D-002, D-011, D-014

### S-012 Transcription + cleaning
- Tier: Sonnet
- Profile: computational
- Depends on: S-011
- Inputs: a2rs/transcribe.py, a2rs/clean.py
- Actions:
  1. Wrap basic_pitch.inference.predict with the D-005 ranges; cache model_output in the work dir.
  2. Implement the D-007 rules.
- Outputs: a2rs/transcribe.py, a2rs/clean.py
- Evidence produced: T-030..T-032
- Done when: green
- Checkpoint: step.S-012
- On failure: If T-030 cannot pass with the D-007 rule → propose an alternative in BLOCKED.md (frozen test)
- Gate: none
- Relevant decisions/claims: C-005, C-006, D-005, D-007

### S-013 Beat grid
- Tier: Sonnet
- Profile: computational
- Depends on: S-011
- Inputs: a2rs/beats.py
- Actions:
  Implement D-006.
- Outputs: a2rs/beats.py
- Evidence produced: T-017, T-018
- Done when: green
- Checkpoint: step.S-013
- On failure: If librosa misses the T-017 tolerance on the click fixture → try `librosa.beat.plp`, then a constant-tempo fit; log
- Gate: none
- Relevant decisions/claims: C-017, D-006

### S-014 Chord grouping
- Tier: Haiku
- Profile: software
- Depends on: S-012
- Inputs: a2rs/chords.py
- Actions:
  Implement onset clustering (30 ms).
- Outputs: a2rs/chords.py
- Evidence produced: T-019
- Done when: green
- Checkpoint: step.S-014
- On failure: —
- Gate: none
- Relevant decisions/claims: D-009

### S-016 Fret mapping (Viterbi)
- Tier: Opus
- Profile: computational
- Depends on: S-014
- Inputs: a2rs/fretmap.py
- Actions:
  Implement D-008 exactly; vectorise state enumeration; cap states per group at 2000 (lowest emission cost).
- Outputs: a2rs/fretmap.py
- Evidence produced: T-010..T-016
- Done when: green
- Checkpoint: step.S-016
- On failure: If T-013 fails due to the state cap → raise the cap to 10000; if still failing → BLOCKED.md
- Gate: none
- Relevant decisions/claims: C-007, D-008

### S-017 Arrangement XML + validator
- Tier: Opus
- Profile: software
- Depends on: S-013, S-016, S-001
- Inputs: a2rs/arrangement.py, tests/schema/instrumental.xsd
- Actions:
  1. Implement D-009 (ebeats, notes, chords, templates, handShapes, anchors, D-017 phrases/sections, single level, tuning, properties).
  2. Implement the D-018 validator.
- Outputs: a2rs/arrangement.py, a2rs/validate.py
- Evidence produced: T-020..T-022, T-026
- Done when: green
- Checkpoint: step.S-017
- On failure: Schema mismatch → consult the Rocksmith2014.XML source; never edit the frozen XSD (R8)
- Gate: none
- Relevant decisions/claims: C-008, D-009, D-017, D-018

### S-018 Pipeline integration
- Tier: Sonnet
- Profile: software
- Depends on: S-017
- Inputs: a2rs/*
- Actions:
  Wire the CLI end-to-end up to arrangement.xml; write notes.mid, pianoroll.png, report.json (D-013).
- Outputs: a2rs/pipeline.py
- Evidence produced: T-023, T-071
- Done when: green
- Checkpoint: step.S-018
- On failure: T-023 below threshold → inspect per-stage outputs; tune within D-005 on synthetic data only; never touch held-out data
- Gate: none
- Relevant decisions/claims: D-013

### S-019 Resume and review mode
- Tier: Sonnet
- Profile: software
- Depends on: S-018
- Inputs: a2rs/pipeline.py
- Actions:
  Stage-level state.json in the work dir; atomic writes; `--review`, `--resume-from`.
- Outputs: a2rs/pipeline.py
- Evidence produced: T-024, T-051, T-052
- Done when: green
- Checkpoint: step.S-019
- On failure: —
- Gate: none
- Relevant decisions/claims: D-013

### S-020 Vendor the PSARC/SNG layer
- Tier: Sonnet
- Profile: software
- Depends on: S-003
- Inputs: 0x0L/rocksmith @ d21b70b926fca00c7da1409e4ccd488fefac247d
- Actions:
  1. Copy `rocksmith/{crypto,psarc,sng}.py` and LICENSE into `a2rs/_vendor/rocksmith/`.
  2. Apply the single D-003 patch (decrepit CFB import with fallback); record it in PATCHES.md with a diff.
  3. Record the upstream commit and file hashes in `a2rs/_vendor/rocksmith/VENDORED.md`.
- Outputs: a2rs/_vendor/rocksmith/**
- Evidence produced: T-065
- Done when: T-065 green; no CryptographyDeprecationWarning under `-W error::DeprecationWarning`
- Checkpoint: step.S-020
- On failure: Any fidelity failure → R1 (oracle test first, then patch)
- Gate: none
- Relevant decisions/claims: C-022, C-024, D-003

### S-021 Port the SNG converter
- Tier: Opus
- Profile: software
- Depends on: S-020, S-017
- Inputs: Rocksmith2014.NET src/Rocksmith2014.Conversion/*.fs (read-only reference)
- Actions:
  1. Port XmlToSng, XmlToSngNote, XmlToSngLevel, ConvertInstrumental, AccuData, NoteFlagFunctions, Utils (1 118 F# lines) into `a2rs/sng/`, one Python function per F# function, F# name in the docstring.
  2. Work section by section in SNG order (beats → … → metadata), running T-067 after each.
- Outputs: a2rs/sng/**
- Evidence produced: T-067
- Done when: T-067 green (field-for-field equality except lastConversionDateTime)
- Checkpoint: step.S-021 + last passing SNG section
- On failure: R9 (bisect by section; never edit the fixture)
- Gate: none
- Relevant decisions/claims: C-027, D-016, R9

### S-022 Port the package assets
- Tier: Opus
- Profile: software
- Depends on: S-020, S-021
- Inputs: Rocksmith2014.NET DLCProject/{SoundBank,Manifest,AggregateGraph}/*, XBlock.fs, ShowLightGenerator.fs, Audio/Volume/*.fs; tests/fixtures/rsnet/*
- Actions:
  1. Port the BNK writer (T-066 oracle: test.bnk), XBlock (T-073 oracle: test.xblock), manifest JSON + HSAN (T-074 oracle: IntegrationTests test_p.psarc entries, volatile fields excluded), aggregate graph, showlights, appid, toolkit.version.
  2. Copy `rsenumerable_root.flat` and `rsenumerable_song.flat` (MIT) into `a2rs/_vendor/res/`.
  3. DDS: Pillow DXT1 at 64/128/256 px; a generated placeholder when no `--art`.
  4. Volume: port per D-019 using pyloudnorm; T-069.
  5. `a2rs.package.build` per D-010.
- Outputs: a2rs/package/**, a2rs/_vendor/res/**
- Evidence produced: T-061, T-063, T-066, T-069, T-073, T-074
- Done when: all green
- Checkpoint: step.S-022 + list of ported modules
- On failure: An oracle mismatch that cannot be explained from the F# source → BLOCKED.md with the diff
- Gate: none
- Relevant decisions/claims: C-002, C-025, C-027, D-010

### S-023 Wwise driver on real hosts
- Tier: Sonnet
- Profile: software
- Depends on: S-022
- Inputs: developer machines with Wwise; `wwise20XX.zip` templates (MIT) vendored into a2rs/_vendor/wwise_templates/
- Actions:
  1. Implement `a2rs.wwise` per D-019.
  2. On Windows (primary) run `a2rs` end to end without `--audio-wem`.
  3. Repeat on macOS and Linux+Wine; record the outcome per host in research/spikes/S7-wwise/.
- Outputs: a2rs/wwise.py, a2rs/_vendor/wwise_templates/*, research/spikes/S7-wwise/*
- Evidence produced: C-015 upgraded; T-050
- Done when: Windows conversion succeeds and T-050 green
- Checkpoint: wwise.hosts
- On failure: All hosts fail → D-015 fallback → BLOCKED (human)
- Gate: none
- Relevant decisions/claims: A-010, C-015, D-015, D-019

### S-024 Package verification
- Tier: Sonnet
- Profile: software
- Depends on: S-022
- Inputs: a2rs/_vendor/rocksmith
- Actions:
  1. Implement `a2rs verify` (T-060..T-064) with the vendored reader.
  2. Add the CI-only job `crosscheck` (Node 22 + psarcjs 1.3.2, `--ignore-scripts`, native image module stubbed as in S6) implementing T-068.
- Outputs: a2rs/verify.py, .github/workflows/crosscheck.yml, tools/crosscheck/check.js
- Evidence produced: T-060..T-064, T-068
- Done when: green
- Checkpoint: step.S-024
- On failure: psarcjs cannot install in CI → keep T-068 as a documented manual check, log in DEVIATIONS.md
- Gate: none
- Relevant decisions/claims: C-001, C-002, C-023

### S-030 End-to-end packages
- Tier: Sonnet
- Profile: software
- Depends on: S-019, S-023, S-024
- Inputs: fixtures
- Actions:
  Run `a2rs` on the guitar and bass synthetic fixtures and one real stem; run verify on each.
- Outputs: out/*.psarc (not committed), results/e2e.json
- Evidence produced: T-025; T-060..T-064 on real outputs
- Done when: all verify reports pass
- Checkpoint: step.S-030
- On failure: —
- Gate: none
- Relevant decisions/claims: —

### S-031 In-game acceptance
- Tier: Fable (Mythos)
- Profile: All
- Depends on: S-030
- Inputs: out/*.psarc
- Actions:
  Hand the PSARCs and instructions to the human per G-002.
- Outputs: plan/GATE_LOG.md
- Evidence produced: SC-2, SC-3; C-028
- Done when: G-002 = proceed
- Checkpoint: gates.G-002
- On failure: `fix` → R3
- Gate: G-002
- Relevant decisions/claims: R3, C-028

### S-032 Performance, security, docs
- Tier: Sonnet
- Profile: software
- Depends on: S-030
- Inputs: —
- Actions:
  1. T-070 on the 4-min fixture. 2. pip-audit (T-054). 3. README: usage, Wwise setup, licences (Wwise not redistributed; datasets not shipped; vendored MIT notices).
- Outputs: README.md, results/perf.json
- Evidence produced: T-053, T-054, T-070
- Done when: green
- Checkpoint: step.S-032
- On failure: Performance miss → profile; only basic-pitch batch/hop settings may change
- Gate: none
- Relevant decisions/claims: —

### S-033 Release candidate
- Tier: Haiku
- Profile: software
- Depends on: S-031, S-032
- Inputs: —
- Actions:
  Final consistency check (manifest, traceability, gates); tag `v0.1.0-rc1` on the generation branch. Do NOT publish a GitHub release without human instruction.
- Outputs: tag
- Evidence produced: none
- Done when: `sha256sum -c` OK; every traceability row complete
- Checkpoint: done
- On failure: —
- Gate: none
- Relevant decisions/claims: —
