# PLAN — audio-to-rocksmith (v3.8: pure-Python runtime, dev-only generated oracles)

**Status: IN PROGRESS — S-002 amendments v3.8 applied 2026-12-05 after independent run 8 (plan/REVIEW.md "v3.8"; D-028 wins). S-002: the human authorised runs 6-9 (DEV-011..DEV-014); v3.8 (D-028) awaits run 9.**
G-000 was re-decided on 2026-12-03 (plan/GATE_LOG.md): oracles are generated once with dev-only .NET (D-020); guitar accuracy is measured on EGSet12 (D-012).
Implementation (S-003 onwards) must not start until S-002 reports 0 open Critical/High risks and a cold-read pass with 0 items.

- Active profiles: software, computational (plan/PROFILE.md)
- Working rules: plan/PROTOCOL.md (tiers, BLOCKED.md, branches, checkpoint schema, hand-off)
- Claims: research/claims.json (counts in .checkpoints/state.json)
- Tests specified: 54 base IDs, 58 with lettered variants (unit 17, integration 9, package/oracle 16, operational/security/perf 12, benchmark 4) — not yet frozen; T-054 and T-068 run as CI jobs; file schemas in plan/SCHEMAS.md
- Steps: 25 · Gates: 3 (G-000, G-001, G-002)
- Risks: premortem/RISK_REGISTER.md (R-001..R-017 author; R-101..R-145, R-201..R-222, R-301..R-321, R-401..R-419, R-501..R-514, R-601..R-613, R-701..R-709, R-801..R-811 independent)

See plan/REVIEW.md for the v1→v2→v3→v3.1→v3.2→v3.3→v3.5 change log.

## Step list at a glance (execution order)
- S-000 Human scope acceptance ← none → **G-000** (done, re-decided)
- S-001 Complete research ← S-000 (done)
- S-002 Independent pre-mortem and cold read ← S-001 (in progress)
- S-004 Environment, packaging metadata and locks ← S-002
- S-005 Generate oracle reference files (dev-only .NET) ← S-002, S-004
- S-003 Fixtures, stubs, tests, red run, freeze ← S-004, S-005
- S-011 Audio input, provenance, CLI shell ← S-003
- S-012 Transcription + cleaning ← S-011
- S-013 Beat grid ← S-011
- S-014 Chord grouping ← S-012
- S-016 Fret mapping (Viterbi) ← S-014
- S-017 Arrangement XML + validator ← S-013, S-016
- S-018 Pipeline integration ← S-017
- S-010 Offline benchmark and parameter tuning ← S-004, S-012, S-013, S-016, S-018 → **G-001**
- S-019 Resume and review mode ← S-018
- S-020 Vendor the PSARC/SNG layer ← S-003
- S-021 Port the SNG converter ← S-020
- S-022 Port the package assets ← S-021
- S-023 Wwise driver (fake-console tested; real hosts at G-002) ← S-022
- S-024 Package verification ← S-022
- S-025 Package pipeline glue (post-XML stages) ← S-019, S-022, S-023, S-024
- S-030 End-to-end packages ← S-025, S-024, **G-001 = proceed**
- S-031 In-game acceptance ← S-030 → **G-002**
- S-032 Performance, security, docs ← S-030
- S-033 Release candidate ← S-031, S-032

## Steps

### S-000 Human scope acceptance
- Tier: Fable (Mythos)
- Profile: All
- Depends on: none
- Inputs: plan/REVIEW.md, plan/ASSUMPTIONS.md
- Actions: present REVIEW.md and A-003, A-010, A-013, A-015, A-017..A-019; record the answer verbatim in plan/GATE_LOG.md.
- Outputs: plan/GATE_LOG.md
- Done when: GATE_LOG.md contains a G-000 entry (2026-09-24, re-decided 2026-12-03)
- Checkpoint: gates.G-000
- On failure: `stop` → halt. `proceed-with-changes` → amend ASSUMPTIONS/DECISIONS, re-run S-002.
- Gate: G-000

### S-001 Complete research (round 3+)
- Tier: Opus
- Profile: All
- Depends on: S-000
- Inputs: research/*
- Actions: dataset licences and splits (C-020, C-021, S8; EGSet12 S11); instrumental XSD (S9); beat grid (S10); integration project metadata
  (`tests/fixtures/rsnet/integration_project.json`); adversarial rounds. Rule (DEV-003): "verified" requires a committed script plus its committed output.
- Outputs: research/rounds/round-1..3.md (rounds 4–5 were author-run, unlogged and invalidated by DEV-003), research/claims.json, tests/schema/instrumental.xsd, tests/fixtures/rsnet/integration_project.json, research/spikes/*
- Done when: met — only C-028 (in-game load) and the corroborated claims listed in claims.json remain below "verified" among load-bearing claims; C-017 refuted and replaced by C-031; C-029 refuted
- Checkpoint: steps.S-001
- On failure: dataset licence forbids evaluation → substitute and log in DEVIATIONS.md.
- Gate: none

### S-002 Independent pre-mortem and cold read
- Tier: Opus
- Profile: All
- Depends on: S-001
- Inputs: whole branch
- Actions:
  1. A fresh-context Opus agent runs a pre-mortem run (runs: `round-2`, `round-4`, `round-6`, `round-8`, `round-10-independent.md`, `round-12-independent.md` = runs 1–6; run 7 = `round-14-independent.md`, run 8 = `round-16-independent.md`, run 9 = `round-18-independent.md`) until 0 open Critical/High remain (max 9 runs in total: cap raised by the human, DEV-011..DEV-014; R-001/R-003 are `accepted (human, gate-dependent)`).
  2. A fresh-context Sonnet agent dry-runs HANDOFF.md + PLAN.md and lists every unresolved question in the COLD_READ.md format; a Haiku agent checks that every referenced
     path/ID exists or is created by an earlier step. Amend; repeat until a pass returns zero items (max 9 passes).
  3. When all three pass, tag the passing commit `plan-frozen`; `impl/main` is created from that tag (PROTOCOL.md).
- Outputs: premortem/round-N.md, premortem/RISK_REGISTER.md, plan/COLD_READ.md, plan/MECHANICAL_CHECK.md, tag `plan-frozen`
- Done when: RISK_REGISTER has 0 open Critical/High (awaiting-confirmation rows count as open); the highest-numbered `COLD_READ*.md` pass = 0 items; the highest-numbered `MECHANICAL_CHECK*.md` = 0 failures
- Checkpoint: premortem.rounds, coldread.passes
- On failure: non-convergence → BLOCKED with options (PROTOCOL.md)
- Gate: none

### S-004 Environment, packaging metadata and locks (moved before S-003)
- v3.6 (D-026 2, 10, 18): the `tests` job puts a failing `dotnet` shim first on PATH and asserts its log stays empty (Linux/macOS; static no-dotnet check on Windows; D-027 2, D-028 11); S-004 also writes `LICENSE`, `NOTICE`, `scripts/fetch_refs.sh`, `scripts/fetch_assets.py`, `a2rs/_backend.py` (D-028 3, 24); `pythonpath = ["."]`; bench lock `--universal`; writes `a2rs/_build_info.json` via `scripts/write_build_info.py`; mido is the MIDI writer.
- v3.3 (D-023 27): CI also has a `tests` job on all three OS runners (`pytest -q -m "not datasets and not wwise_host"`, Wwise faked); writes `a2rs/_build_info.json` at build time (D-023 23).
- Tier: Sonnet
- Profile: software
- Depends on: S-002
- Inputs: requirements.lock, plan/ENVIRONMENT.md
- Actions:
  1. Create `pyproject.toml` (package `a2rs`, console script `a2rs`, Python 3.11, direct runtime deps per D-004), `.gitignore` (out/, work/, refs/, results/*.local), `LICENSE` (A-019).
  2. Compile per-OS locks from the Linux sandbox with `uv pip compile --generate-hashes --python-version 3.11 --python-platform {x86_64-unknown-linux-gnu | x86_64-pc-windows-msvc | aarch64-apple-darwin}`: `requirements-{linux,win,mac}.lock`; dev lock `requirements-dev.lock`
     (pytest, pytest-timeout, hypothesis, pip-audit, lxml, psutil); benchmark lock `requirements-bench.lock` (mir_eval, jams, pyyaml, soundfile, librosa) compiled with the runtime lock as a constraint (`-c`).
     Record each lock's SHA-256 in plan/ENVIRONMENT.md and `.checkpoints/state.json`.
  3. `scripts/fetch_refs.sh` clones the two pinned reference repos into `refs/`.
  4. CI matrix: `ubuntu-latest` (x86-64), `windows-latest`, `macos-latest` (arm64) — floating labels, because pinned macOS images are retired (macos-13 in Dec 2025, macos-14 in Nov 2026). macOS support policy: best effort on the current `macos-latest`. Each job installs its lock and imports `basic_pitch`, `construct`, `cryptography`, `PIL`, `pyloudnorm`, `defusedxml`;
     each uploads its backend (TensorFlow vs CoreML) as an artifact; the implementer downloads them (`gh run download`) into `results/env.json`. The ENVIRONMENT.md check is backend-aware (no bare `import tensorflow`).
  5. Add `.gitattributes` (`tests/** -text`, `*.sng *.psarc *.wem *.bnk *.wav *.ogg *.flac *.dds *.png binary`). If the session's token lacks the `workflow` scope the workflow files are committed but CI-dependent done-whens are verified locally with `scripts/ci_local.sh` and the human confirms CI later (PROTOCOL.md).
- Outputs: pyproject.toml, requirements*.lock, a2rs/_build_info.json, scripts/write_build_info.py, scripts/fetch_refs.sh, scripts/ci_local.sh, .github/workflows/ci.yml, results/env.json, LICENSE, .gitignore, .gitattributes
- Done when: the CI import job is green on every OS that resolves; an OS that cannot resolve TensorFlow/CoreML is listed as unsupported in DEVIATIONS.md
- Checkpoint: env.locks
- On failure: macOS resolves to CoreML (expected, R-116) → accept if import succeeds; G-001 numbers are labelled Linux+TensorFlow only.
- Gate: none

### S-005 Generate oracle reference files (dev-only .NET) — **runs in GitHub CI (`oracles.yml`)**
- v3.8 (D-028 2, 3, 9): S-005a (agent) writes the fetch script, generator, harness and `.github/workflows/oracles.yml`; S-005b dispatches the workflow, downloads the artifact and records it; third-party inputs are fetched, never committed; oracle package cases use stub WEMs; structural mode refines D-020.
- v3.3 (D-023 5-10): add `fix_ms` (SNG-only), normalise package-case XML through `Load→Save`, per-case `tests/oracle/package/<case>/{project.json,tones,ids.json}`, graph UUID/LLID pre-declared volatile, harness as `.fsproj` with lock file, write the fixture path table (full upstream paths).
- Tier: Opus (harness) + human (execution)
- Profile: software
- Depends on: S-002, S-004
- Inputs: Rocksmith2014.NET @ b87c9a3 (`refs/`), D-020, research/spikes/S5-pyrocksmith-real-fixtures/oracle_fixture_sha256.txt
- Actions:
  1. Fixtures (no .NET needed; done by the agent): `scripts/fetch_refs.sh` extracts every MIT fixture the tests need with `git show`/`git archive` (no checkout line-ending conversion) into the git-ignored `tests/fixtures/rsnet/<path from the upstream repo root>` (never committed, D-028 item 3) (so `tests/…` and `src/…` prefixes are kept, no name collisions), located with `git ls-files | grep`:
     `instrumental.{xml,sng}`, `instrumental_capo.xml`, `packed_pc.sng`, `packed_mac.sng`, the unpacked SNG, `PSARC.Tests/test_p.psarc`, `partially_compressed_test_p.psarc`, `IntegrationTests/psarc/test_p.psarc`,
     `IntegrationTests/project/{arr_lead_RS2.xml,arr_bass_RS2.xml,BWV0573.wem,BWV0573_preview.wem,cover.png}`, `Audio.Tests/BWV0573_{wave.wav,wwise.wem,vorbis.ogg,flac.flac}`, `DLCProject.Tests/test.bnk`, `src/Rocksmith2014.DLCProject/res/rsenumerable_{root,song}.flat`,
     `src/Rocksmith2014.Audio/Wwise/wwise20{19,21,22,23}.zip`, upstream `LICENSE` copied as `LICENSE-Rocksmith2014.NET`. Write `tests/fixtures/rsnet/PATHS.md` (logical name → full path, D-024 item 15), `tests/fixtures/rsnet/MANIFEST.sha256` and `MANIFEST.md` (hash, upstream path, purpose, using test). The S5 hash list is left unchanged (spike evidence).
  2. Write and commit `tests/fixtures/make_oracle_xml.py` (D-020 cases, seed 0), `tools/gen_oracles/` (harness, README, `packages.lock.json`) and `tools/gen_oracles/extract_ids.py`. The harness is reviewed (a fresh agent reads it; DEV log) **before** execution.
  3. **Execution in GitHub CI** (D-028 item 2): dispatch `.github/workflows/oracles.yml` (`gh workflow run`, or the human presses "Run workflow"); two runs, the second in a fresh process ≥ 61 s later; the agent downloads the artifact into `tests/oracle/**` and writes `GENERATOR.md`.
  4. Sanity checks: the oracle SNG of `fix_instrumental` has 12 levels; the debug XML of each package case equals its input (fixed point); every BNK DIDX file ID equals its WEM entry name; observed differences ⊆ the pre-declared volatile set.
  5. Build `tests/expected/psarc_entries_{guitar,bass}.json` from the oracle packages; write `.checkpoints/state.json oracle.mode = "exact"` (or `"structural"`, D-020).
  6. Records for frozen tests (D-026 item 6): `research/spikes/S13-fixtures/fixture_facts.py` + output (per upstream fixture: max fret, `<capo>`, `ignore` count, fretted notes outside their anchor, time monotonicity) and `loudness.py` + output (pyloudnorm L of the BWV0573 wav, ogg, flac variants). BWV0573 facts for T-025/S-030: record in `research/spikes/S13-bwv0573/README.md` (committed script + output): WEM durations/headers of `BWV0573_wwise.wem` (42.48 s) and `BWV0573.wem` (52.48 s), first-sound time of the wav (≈ 0.49 s).
- Outputs: tests/fixtures/rsnet/{PATHS.md,MANIFEST.sha256,MANIFEST.md} (hashes only; the fetched files are git-ignored), .github/workflows/oracles.yml, tests/oracle/structural_cases.json (structural mode only), tests/fixtures/make_oracle_xml.py, tools/gen_oracles/**, tests/oracle/**, tests/expected/*.json, research/spikes/S13-bwv0573/, research/spikes/S13-fixtures/
- Done when: `sha256sum -c` passes for MANIFEST.sha256 and ORACLE_MANIFEST.sha256; sanity checks hold; no difference outside the pre-declared volatile set
- Checkpoint: oracle.mode, oracle.manifest = sha256 of ORACLE_MANIFEST.sha256
- On failure: the CI run cannot produce oracles → BLOCKED(human); the human may choose `structural` mode (fully specified in D-020), which weakens A-003 and is stated in the README. A difference outside the pre-declared set → BLOCKED with the diff (never extend the list silently).
- Gate: none (human execution)
- Relevant decisions/claims: D-020, C-029 (refuted), C-030, C-037

### S-003 Fixtures, stubs, tests, red run, freeze
- v3.6 (D-026 1, 6, 8, 12, 13, 14): S-003 writes `t023_thresholds.json` from spike S14's upper bound minus 0.10 (fixture contract in D-026 item 1), copies `fixture_facts.json`/`loudness.json`, writes `tests/helpers/wwise_hash.py` and the T-068 `check.js` contract; the FROZEN header goes on `.py`/`.js` files only; BLOCKED if `U < 0.80`.
- v3.5 (D-025 3, 9, 18): S-003 first runs spike S14 (T-023 thresholds), stubs the vendored module names, and lists the Outputs above. v3.4 (D-024 3, 8, 15, 25): S-003 also writes `tools/crosscheck/check.js` (frozen), `tests/helpers/paths.py` and `tests/helpers/schemas.py`, and fully implements `a2rs/types.py` and `a2rs/errors.py` (T-003 is green; all other tests red; 0 collection errors). v3.3 (D-023 1-5): helpers in `tests/helpers/` are frozen; extra stubs (`provenance.collect`, `params.load`, `scripts/benchmark.py`, `scripts/wwise_selftest.py`) with a `conftest.py` path rule; only small non-audio fixtures are committed (`events_raw.json`, expected JSON), audio is rendered at test time; `make_stub_wem.py`; red = NotImplementedError or missing artefact, 0 collection errors; fake-console T-076 is red, real-host variant is `wwise_host`-marked.
- Tier: Opus
- Profile: software, computational
- Depends on: S-004, S-005
- Inputs: plan/DECISIONS.md, plan/SCHEMAS.md, tests/SPEC.md, tests/oracle/** (or the structural-mode inputs), tests/fixtures/rsnet/MANIFEST.sha256, refs/ (re-run `scripts/fetch_refs.sh` if missing)
- Actions:
  1. Verify the manifests (rsnet, oracle). Create `a2rs/` with every interface in D-002 raising NotImplementedError; `a2rs/_vendor/rocksmith/__init__.py` is a stub whose attribute access raises NotImplementedError (so imports succeed and tests fail red, no collection errors); `a2rs/params.json` with the D-005 defaults.
  2. Write `tests/fixtures/make_fixtures.py` (seed 0; only small non-audio outputs are committed under `tests/fixtures/generated/`, D-023 item 4) and every test in tests/SPEC.md. Dataset tests carry `@pytest.mark.datasets`.
  3. `pytest -q` → every test except T-003 fails with NotImplementedError or a missing artefact (dataset and `wwise_host` tests skipped), zero collection errors.
  3b. (v3.7/v3.8: D-027 3, 6; D-028 8) Before freezing: install Node 22 + `psarcjs@1.3.2 --ignore-scripts`, dry-run `check.js` as D-028 item 8 describes and record `research/spikes/S6-psarcjs-crosscheck/LAYER.md`; cross-check `wwise_hash.py` against both `flat_guitar` oracle BNKs.
  4. `sha256sum` all test files, small fixtures, oracle files, schema and expected files and the generators and `tools/crosscheck/check.js` into `tests/FROZEN_MANIFEST.sha256` (`scripts/benchmark.py` and `scripts/wwise_selftest.py` are stubs, not frozen; D-027 item 8); add the constant FROZEN header line **first**, then hash (D-025 item 18); add `.github/workflows/freeze.yml` (ubuntu) running `sha256sum -c`.
- Outputs: a2rs/** (stubs; `types.py` and `errors.py` fully implemented), tests/** (incl. `tests/helpers/**`, `tests/conftest.py`, `tests/fixtures/generated/t023_thresholds.json`), tools/crosscheck/check.js, scripts/benchmark.py, scripts/wwise_selftest.py, .github/workflows/freeze.yml, research/spikes/S14-t023-thresholds/*, research/spikes/S6-psarcjs-crosscheck/LAYER.md, tests/fixtures/generated/{fixture_facts,loudness}.json, tests/helpers/wwise_hash.py
- Evidence produced: T-001..T-078 incl. lettered variants (red; T-054, T-068 are CI jobs; dataset and Wwise-host tests skipped)
- Done when: `pytest -q` exit ≠ 0 with 0 collection errors; `sha256sum -c tests/FROZEN_MANIFEST.sha256` OK
- Checkpoint: freeze.hash = manifest sha256
- On failure: a test that cannot fail cleanly → fix before freezing. After the freeze: Test Challenge Rule (R8).
- Gate: none
- Relevant decisions/claims: D-002, D-016, D-018

### S-011 Audio input, provenance, CLI shell
- Tier: Sonnet
- Profile: software
- Depends on: S-003
- Inputs: a2rs/audio.py, a2rs/cli.py
- Actions:
  1. `audio.load` (soundfile; magic-byte validation per T-002; channel-mean mono).
  2. Provenance (D-014), CLI parsing and exit-code mapping (D-011, D-002 errors), metadata sanitising and DLC key rule (D-010a); set the thread env vars of plan/ENVIRONMENT.md at CLI start, before importing TensorFlow.
- Outputs: a2rs/audio.py, a2rs/provenance.py, a2rs/cli.py, a2rs/meta.py, a2rs/io.py (a2rs/errors.py already exists from S-003)
- Evidence produced: T-001, T-002, T-003, T-053a, T-072a
- Done when: those tests green
- Checkpoint: steps.S-011
- On failure: retry once; then BLOCKED.md
- Gate: none
- Relevant decisions/claims: D-002, D-011, D-014

### S-012 Transcription + cleaning
- Tier: Sonnet
- Profile: computational
- Depends on: S-011
- Inputs: a2rs/transcribe.py, a2rs/clean.py
- Actions:
  1. Wrap `basic_pitch.inference.predict` (temp 22.05 kHz WAV; runtime-derived frequency range D-005; `multiple_pitch_bends=True`); verify the pitch-bend unit against the basic-pitch source and record it in claims.json; cache `model_output` as `.npz` (D-002).
  2. Re-run the S3 spike recording velocities and overlaps for the bass octave rule (R-132); implement D-007 in its stated order.
- Outputs: a2rs/transcribe.py, a2rs/clean.py, research/spikes/S3-basic-pitch-synthetic/ (re-run output)
- Evidence produced: T-030, T-031, T-032
- Done when: green
- Checkpoint: steps.S-012
- On failure: T-030 cannot pass with the D-007 rule → propose an alternative in BLOCKED.md (frozen test)
- Gate: none
- Relevant decisions/claims: C-005, C-006, D-005, D-007

### S-013 Beat grid
- v3.3 (D-023 17-18): implements D-006 only (D-006a is S-018); x/8 time signatures are rejected with `InputError`.
- Tier: Sonnet
- Profile: computational
- Depends on: S-011
- Inputs: a2rs/beats.py
- Actions: implement D-006 in full (steps 0–6 and the two trailing rules; x/4 time signatures; x/8 → `InputError`); the lead-in (D-006a) belongs to S-018.
- Outputs: a2rs/beats.py
- Evidence produced: T-017, T-018
- Done when: green
- Checkpoint: steps.S-013
- On failure: T-017 tolerance missed on the click fixture → inspect S10 `refine.py`/`drift.py`; a constant-tempo fit already failed at ±2 % drift (C-031), so do not fall back to it; try `librosa.beat.plp` as the raw beat source, log in DEVIATIONS.md
- Gate: none
- Relevant decisions/claims: C-031, D-006

### S-014 Chord grouping
- Tier: Haiku
- Profile: software
- Depends on: S-012
- Inputs: a2rs/chords.py
- Actions: implement D-009b (chaining, inclusive 30 ms, strum extension).
- Outputs: a2rs/chords.py
- Evidence produced: T-019
- Done when: green
- Checkpoint: steps.S-014
- On failure: —
- Gate: none
- Relevant decisions/claims: D-009b

### S-016 Fret mapping (Viterbi)
- Tier: Opus
- Profile: computational
- Depends on: S-014
- Inputs: a2rs/fretmap.py
- Actions: implement D-008 exactly (definitions, capo semantics, state cap ordering).
- Outputs: a2rs/fretmap.py
- Evidence produced: T-010..T-016
- Done when: green
- Checkpoint: steps.S-016
- On failure: T-013 fails due to the state cap → raise the cap to 10000; still failing → BLOCKED.md
- Gate: none
- Relevant decisions/claims: C-007, D-008

### S-010 Offline benchmark and parameter tuning
- v3.5 (D-025 3, 5, 12, 18): evaluates grid candidates through `A2RS_PARAMS_PATH`; `scripts/benchmark.py` imports bench-only packages lazily; Outputs include `results/final_runs.log` and `.github/workflows/results.yml`. v3.4 (D-024 6): runs after S-018; T-023 is a hard grid constraint and `pytest -q -m "not datasets and not wwise_host"` over the tests of already-`done` steps must be green before `params.json` is written. v3.3 (D-023 26, 31): also outputs `results/final_runs.log` and `.github/workflows/results.yml`; unreachable dataset host → BLOCKED(human) naming the hosts.
- Tier: Opus
- Profile: computational
- Depends on: S-012, S-013, S-016, S-018 (and S-004 `requirements-bench.lock`)
- Inputs: datasets (outside the repo, `A2RS_DATASETS` dir), a2rs.transcribe/clean/beats/fretmap
- Actions:
  1. Download and md5-check GuitarSet and EGSet12 (all 12 wavs) and stream-extract the Slakh test-split bass subset; write `results/datasets.sha256`.
  2. Implement `scripts/benchmark.py` per D-012 (inference cache, summed-count micro-average, bootstrap CI, onset-alignment check for EGSet12, exclusions listed).
  3. Tune guitar on the GuitarSet tuning set (all 358 processed excerpts, D-026 item 16) with the D-005 grid; write `a2rs/params.json` with the tuning log (S-010 is its only writer).
  4. `--final`: evaluate EGSet12 guitar and Slakh test bass; report GuitarSet as the in-training upper bound; write `results/benchmark.json`, `results/final_runs.json` and the 5-per-instrument piano-rolls.
- Outputs: scripts/benchmark.py, a2rs/params.json, results/final_runs.log, .github/workflows/results.yml, results/benchmark.json, results/final_runs.json, results/datasets.sha256, results/pianorolls/
- Evidence produced: T-040..T-043; SC-4 value
- Done when: T-040..T-043 pass (with datasets) and G-001 is answered
- Checkpoint: benchmark.done, F1 values
- On failure: compute over the D-012 budget → reduce the grid to the 12 configs fixed in D-028 item 20, log; Slakh unreachable → report bass "not measured" and ask at G-001
- Gate: G-001
- Relevant decisions/claims: D-005, D-012, R4–R6, R11

### S-017 Arrangement XML + validator
- v3.3 (D-023 16-17, 30): `arrangement.build` takes `list[list[FretNote]]`, `max_fret`, `tone_key`; anchor span rule; validator codes E001–E013 and W001–W004.
- Tier: Opus
- Profile: software
- Depends on: S-013, S-016
- Inputs: a2rs/arrangement.py, a2rs/validate.py, tests/schema/instrumental.xsd, the `integration_project` fixture (per `PATHS.md`) (tone source)
- Actions:
  1. Copy the default tone JSONs from the fixture (D-009a).
  2. Implement D-009 (ebeats, notes, chords, templates, handShapes, anchors with width max(4, span+1), phrases/sections layout, single level, tuning, properties, bends).
  3. Implement the D-018 validator with codes E001–E013, W001–W004.
- Outputs: a2rs/arrangement.py (incl. `default_tone`, `write_tone`, `parse_fretnotes`), a2rs/validate.py, a2rs/_vendor/res/default_tone_{guitar,bass}.json
- Evidence produced: T-020, T-021, T-022, T-026, T-028, T-029
- Done when: green
- Checkpoint: steps.S-017
- On failure: schema mismatch → consult the Rocksmith2014.XML source; never edit the frozen XSD (R8)
- Gate: none
- Relevant decisions/claims: C-008, D-009, D-009a, D-017, D-018

### S-018 Pipeline integration
- v3.5 (D-025 2, 4, 6, 15, 16): pre-S-025 run behaviour, `--resume-from xml` writes `arrangement.regen.xml` and `notes.mid` (never overwrites the XML; D-026 3), notes.json time base, phrase-iteration rule, auto-`verify`, `RunArgs`. v3.4 (D-024 3, 18-19, 22-23, 27-29): `apply_lead_in` returns shifted events; output name, params hash, grid/songLength rule, notes.mid content. v3.3 (D-023 13, 15, 17): owns D-006a (`apply_lead_in`, backwards grid extension), stage list and `RunArgs`, combined dropped fraction and exit 5 rule; `clean.run(strict=)`.
- Tier: Sonnet
- Profile: software
- Depends on: S-017
- Inputs: a2rs/*
- Actions: wire the CLI end to end up to arrangement.xml; implement `pipeline.apply_lead_in` with `--audio-offset`/`--drop-early-notes` (D-006a); `--review` and `--work`; write notes.mid, notes.json, arrangement.xml, pianoroll.png, report.json (D-013, D-026 4).
- Outputs: a2rs/pipeline.py
- Evidence produced: T-023, T-027, T-071, T-072b
- Done when: green
- Checkpoint: steps.S-018
- On failure: T-023 below threshold → inspect per-stage outputs and fix the stage; **do not change `params.json`** (D-005: its only writer is S-010; a change after G-001 invalidates G-001, R11)
- Gate: none
- Relevant decisions/claims: D-006a, D-013

### S-019 Resume and review mode
- v3.8 (D-028 7, 12, 13, 19): `--review`/`notes.json` moved to S-018, exit-14 mechanism, `ParsedXml`, strum look-ahead.
- v3.7 (D-027 3, 4, 8, 9, 20): `check.js` contract and layer dry-run, `parse_arrangement`, frozen-set definition, T-078 exit codes, ownership fixes.
- v3.6 (D-026 3, 4): `--resume-from xml` re-emits `arrangement.regen.xml` and `notes.mid` via `parse_fretnotes`; `--review` also writes `notes.json` and `report.json`.
- v3.3 (D-023 12-13): `--events-json`, auto-resume on matching hashes, `A2RS_FAULT` subprocess fault injection.
- Tier: Sonnet
- Profile: software
- Depends on: S-018
- Inputs: a2rs/pipeline.py
- Actions: `work/<slug>/state.json` (stage list, input/params hashes), atomic writes, `--review`, `--resume-from {transcribe,xml}` with the D-013 semantics (stages up to arrangement.xml; the post-XML stages are added by S-025), `fault_hook`, `io.atomic_write` (created in S-011), defusedxml for user-edited XML, 0700 work dir (`--review` and `notes.json` belong to S-018, D-028 7).
- Outputs: a2rs/pipeline.py, a2rs/state.py
- Evidence produced: T-024, T-051, T-052, T-053b
- Done when: green
- Checkpoint: steps.S-019
- On failure: —
- Gate: none
- Relevant decisions/claims: D-013, D-021

### S-020 Vendor the PSARC/SNG layer
- Tier: Sonnet
- Profile: software
- Depends on: S-003
- Inputs: 0x0L/rocksmith @ d21b70b926fca00c7da1409e4ccd488fefac247d (`refs/`)
- Actions:
  1. Replace the stub with `a2rs/_vendor/rocksmith/{crypto,psarc,sng}.py` and every file they import, plus LICENSE, in `a2rs/_vendor/rocksmith/`; rewrite imports to the vendored path (PATCHES.md).
  2. Apply the D-003 CFB import patch with fallback; record a diff in PATCHES.md.
  3. Record the upstream commit and file hashes in `VENDORED.md` (read by provenance, D-014).
- Outputs: a2rs/_vendor/rocksmith/**, a2rs/_vendor/VENDORED.md, a2rs/_vendor/PATCHES.md
- Evidence produced: T-065
- Done when: T-065 green, including: importing `crypto.py` under `-W error::cryptography.utils.CryptographyDeprecationWarning` succeeds (the whole-suite filter is not used)
- Checkpoint: steps.S-020
- On failure: any fidelity failure → R1 (oracle test first, then patch)
- Gate: none
- Relevant decisions/claims: C-022, C-024, D-003, D-021

### S-021 Port the SNG converter
- Tier: Opus
- Profile: software
- Depends on: S-020
- Inputs: Rocksmith2014.NET `src/Rocksmith2014.Conversion/*.fs` and the Rocksmith2014.XML C# reader types (read-only reference, `refs/`); tests/oracle/sng/*
- Actions:
  0. Count the reader subset the converter needs with `wc -l` and record it in claims.json C-027 (estimate so far).
  1. Port XmlToSng, XmlToSngNote, XmlToSngLevel, ConvertInstrumental, AccuData, NoteFlagFunctions, Utils (1 118 lines) and the instrumental XML reader types (≈ 400 lines) into `a2rs/sng/`; one Python function per F# function, F# name in the docstring.
  2. Work in the D-016 section order, running the per-section comparison after each section; `Note.hash` = CRC32 of the packed fields; time strings truncated to 3 decimals (D-016).
- Outputs: a2rs/sng/**, a2rs/sng/LICENSE-Rocksmith2014.NET
- Evidence produced: T-067
- Done when: T-067 green for every oracle case
- Checkpoint: steps.S-021 + last passing SNG section
- On failure: R9
- Gate: none
- Relevant decisions/claims: C-027, D-016, R9

### S-022 Port the package assets
- Tier: Opus
- Profile: software
- Depends on: S-021
- Inputs: Rocksmith2014.NET DLCProject/{SoundBank,Manifest,Tone,ToneDescriptors,Attributes,AggregateGraph}, XBlock.fs, ShowLightGenerator.fs, PackageBuilder.fs, Preview.fs, AudioFader.fs, DDS.fs, Audio/Volume/*.fs; tests/oracle/**
- Actions:
  1. Port the project-level generators (D-002 table): `bnk.write(project, ids)` (T-066), `xblock.create` (T-073), `manifest.create` + `hsan.create` + `graph.create` + `showlights.create` + appid + toolkit.version (T-074), against the generated oracles.
  2. Copy `rsenumerable_{root,song}.flat` (MIT) into `a2rs/_vendor/res/`.
  3. DDS: Pillow DXT1 at 64/128/256 px; art handling and placeholder (D-010).
  4. Volume per D-019 with pyloudnorm and half-away-from-zero rounding (T-069); DLC key/ID policy and `ids.json` reuse (D-010a, T-075).
  5. `a2rs.package.build` per D-010 (writes entries; `verify` checks them in S-024).
- Outputs: a2rs/package/** (incl. `ids.py`, `volume.py`, `appid.py`, `toolkit.py`), a2rs/_vendor/res/**, a2rs/package/LICENSE-Rocksmith2014.NET
- Evidence produced: T-066, T-069, T-073, T-074, T-075a (T-077 is evaluated in S-024; the hash form is fixed by `tests/helpers/wwise_hash.py` (D-026 item 12) from the F# source)
- Done when: all green
- Checkpoint: steps.S-022 + list of ported modules
- On failure: an oracle mismatch that cannot be explained from the F# source → regenerate once (R9); still unexplained → BLOCKED.md with the diff
- Gate: none
- Relevant decisions/claims: C-002, C-025, C-027, D-010, D-010a

### S-023 Wwise driver (fake-console tested; real hosts at G-002)
- Tier: Sonnet
- Profile: software
- Depends on: S-022
- Inputs: the four `wwise20*.zip` templates, fetched by `a2rs fetch-assets` (D-028 3; not committed)
- Actions:
  0. Resolve the four templates through `a2rs.assets.path` (fetched into `A2RS_ASSET_DIR`, D-028 3).
  1. Implement `a2rs.wwise` per D-019 (finder with `WWISEROOT` first on every OS, template extraction, argument-list invocation, 600 s timeout, header fix) and `wwise.preview_excerpt`.
  2. Test it with a fake `WwiseConsole` executable (a script that emits a fixture WEM) selected through `WWISEROOT`: T-050 (exit 11/12) and T-076.
  3. Write `scripts/wwise_selftest.py` (standard library + soundfile only, so it runs on a host without the TensorFlow stack) and `research/spikes/S7-wwise/README.md` (empty result table, plus a line for "Wwise versions the Audiokinetic Launcher offers today", C-040). The **human** runs it on a Windows (primary), macOS and Linux+Wine host right after this step — not only at G-002 — and pastes the output there; until then the supported versions are unverified.
- Outputs: a2rs/wwise.py, a2rs/_vendor/wwise_templates/*, scripts/wwise_selftest.py, research/spikes/S7-wwise/README.md
- Evidence produced: T-050, T-076 (fake console); real-host rows are filled by the human (C-015, C-040)
- Done when: T-050 and T-076 green with the fake console
- Checkpoint: steps.S-023
- On failure: R10
- Gate: none
- Relevant decisions/claims: A-010, C-015, D-015, D-019, R10

### S-024 Package verification
- v3.3 (D-023 21, 28): verify reads per block with a cumulative cap; the cross-check package is built with `package.build` from the `flat_guitar` oracle XML and a stub WEM; also outputs `.github/workflows/audit.yml` and `tools/crosscheck/package-lock.json` (`npm ci --ignore-scripts`); T-054 = zero un-waived advisories.
- Tier: Sonnet
- Profile: software
- Depends on: S-022
- Inputs: a2rs/_vendor/rocksmith
- Actions:
  1. Implement `a2rs verify PSARC [--xml XML]` (T-060..T-064, T-077) with the vendored reader and the 512 MB entry cap.
  2. CI jobs: `crosscheck` (Python job builds a package with `package.build` from the `flat_guitar` oracle XML plus a stub WEM and uploads it; Node 22 + psarcjs 1.3.2 `--ignore-scripts`, native image module stubbed as in S6, implements T-068) and `audit` (pip-audit, T-054).
- Outputs: a2rs/verify.py, SECURITY.md (empty waiver list), scripts/audit_waivers.py, .github/workflows/crosscheck.yml, .github/workflows/audit.yml, tools/crosscheck/package-lock.json (`check.js` is written and frozen in S-003)
- Evidence produced: T-060..T-064 (T-063's pipeline half is T-078), T-068, T-077, T-053c
- Done when: green
- Checkpoint: steps.S-024
- On failure: psarcjs cannot install in CI → keep T-068 as a documented manual check, log in DEVIATIONS.md
- Gate: none
- Relevant decisions/claims: C-001, C-002, C-023

### S-025 Package pipeline glue (post-XML stages)
- v3.6 (D-026 3, 4, 11): depends on S-024; adds the `verify` stage (exit 14) after `package`; `--resume-from xml` never overwrites the user's XML (writes `arrangement.regen.xml`).
- v3.3 (D-023 13-14, 22): uses the stage names of D-023 item 13; `songLength` from the WEM header, fixtures rendered at the stub WEM duration.
- Tier: Sonnet
- Profile: software
- Depends on: S-019, S-022, S-023, S-024
- Inputs: a2rs/pipeline.py, a2rs/sng, a2rs/package, a2rs/wwise
- Actions: implement the stages after `arrangement.xml`: `--resume-from xml`, lead-in padding of the audio (`audio_padded.wav`) and Wwise conversion or `--audio-wem` handling (WEM duration read from the header), preview excerpt/WEM, `sng.from_xml`, `package.build` with the D-010a ID reuse, the WAV-duration = `songLength` assertion (±0.5 s), final `_p.psarc` via `io.atomic_write`, the post-XML `report.json` fields, exit codes 10–13.
- Outputs: a2rs/pipeline.py (extended)
- Evidence produced: T-025, T-075b, T-078 (exit codes 11, 12, 14)
- Done when: green
- Checkpoint: steps.S-025
- On failure: —
- Gate: none
- Relevant decisions/claims: D-006a, D-010, D-010a, D-015

### S-030 End-to-end packages
- v3.3 (D-023 14, 29): synthetic fixtures are rendered at the WEM duration (stub); failure path: flags tried in order, then the T-025 synthetic-events package labelled "sync check limited", else BLOCKED; T-068/T-077 on pipeline output are evidence here.
- Tier: Sonnet
- Profile: software
- Depends on: S-025, S-024, **G-001 = proceed (or ship-with-documented-accuracy)**; if G-001 = stop, this step and everything after do not run
- Inputs: fixtures
- Actions:
  1. Real-audio case: run the full pipeline on `BWV0573_wave.wav` with `--audio-wem BWV0573_wwise.wem --drop-early-notes` (matching audio and chart); use the loop of D-024 item 24 (instrument outer, cumulative flag sets inner) and keep the first run with exit 0 and dropped fraction ≤ 10 %; record the choice in `results/e2e.json`; verify.
  2. Synthetic guitar and bass fixtures rendered at the stub-WEM duration (`make_stub_wem.py`): **verify-only** packages, labelled "no audio match" (not for the in-game sync check).
  3. Write `out/README-G002.txt`: the commands the human runs with real Wwise for the synthetic WAVs (rendered by `make_fixtures.py` into `out/fixtures/`) and for their own stem.
  4. `results/e2e.json` per SCHEMAS.md; `out/` is git-ignored.
- Outputs: out/*.psarc (not committed), results/e2e.json, out/README-G002.txt
- Evidence produced: T-060..T-064, T-077 on real outputs
- Done when: all verify reports pass
- Checkpoint: steps.S-030
- On failure: —
- Gate: none

### S-031 In-game acceptance
- Tier: Fable (Mythos)
- Profile: All
- Depends on: S-030
- Inputs: out/*.psarc, out/README-G002.txt, research/spikes/S7-wwise/README.md
- Actions: hand the packages to the human (PROTOCOL.md hand-off), with: (1) the BWV0573 package (audio matches the chart; first in-game sync check), (2)–(3) packages the human builds with Wwise
  from the supplied WAV and from their own stem using the README commands; the human also pastes the Wwise self-test output for their host(s). `fix` → R3, at most 3 rounds.
- Outputs: plan/GATE_LOG.md
- Evidence produced: SC-2, SC-3; C-028; Wwise host results
- Done when: G-002 = proceed
- Checkpoint: gates.G-002
- On failure: `fix` → R3
- Gate: G-002

### S-032 Performance, security, docs
- v3.3 (D-023 14): T-070 = real transcription to `arrangement.xml` (`--review`) on the 240 s fixture plus packaging with a 240 s stub WEM, summed against NFR-1.
- Tier: Sonnet
- Profile: software
- Depends on: S-030
- Inputs: —
- Actions: T-070 per SPEC (real transcription with `--review` on the 240 s fixture, then packaging with `make_stub_wem.py 240` via `--events-json`; total time summed, RSS = maximum; record the reference machine); T-054 (CI job); `SECURITY.md` (waivers, R7); `THIRD_PARTY.md` (D-022); README: usage, Wwise setup and supported versions, licences
  (Wwise not redistributed, datasets not shipped, vendored notices), dataset citations (D-012), accuracy statement with the held-out numbers and the in-training caveat, macOS backend note, Python 3.11 end-of-life note.
- Outputs: README.md, SECURITY.md, THIRD_PARTY.md, results/perf.json
- Evidence produced: T-054, T-070 (T-053a–c already green)
- Done when: green
- Checkpoint: steps.S-032
- On failure: performance miss → profile; only basic-pitch batch size and the thread settings may change
- Gate: none

### S-033 Release candidate
- Tier: Haiku
- Profile: software
- Depends on: S-031, S-032
- Inputs: —
- Actions: final consistency check (the three manifests `FROZEN_MANIFEST.sha256`, `tests/oracle/ORACLE_MANIFEST.sha256`, `tests/fixtures/rsnet/MANIFEST.sha256`; traceability — this step sets each Status to `met` or records the human waiver; gates); tag `v0.1.0-rc1` on `impl/main` and push the tag. Do NOT create a GitHub release without human instruction.
- Outputs: tag
- Done when: `sha256sum -c` OK for all three manifests; every traceability row has status `met` or an explicit human waiver
- Checkpoint: steps.S-033
- On failure: —
- Gate: none
