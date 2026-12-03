# Cold read, pass 3 (plan v3.2)

Reader: an implementing engineer with only this repo (branch `review/plan-v3`). I read PROTOCOL, PLAN, DECISIONS, SPEC, SCHEMAS, HANDOFF, GATES and
TRACEABILITY, and skimmed `.checkpoints/state.json`, ENVIRONMENT, ASSUMPTIONS and COLD_READ (passes 1-2) to avoid repeating fixed items. Line numbers are
those of the files as they stand on this branch. Severity: blocking = cannot proceed without a human or a guess that may be wrong; major = a frozen test or
interface would have to be invented; minor = resolvable by a reasonable guess but should be fixed before the freeze.

## Counts and cross-file consistency

- **CR-301 [major] Test counts disagree between three files.**
  plan/PLAN.md:10 "Tests specified: 57 (unit 17, integration 9, package/oracle 16, operational/security/perf 11, benchmark 4)". tests/SPEC.md lists unit 17, integration 9,
  package/oracle **15** (T-060..T-069 = 10, T-073..T-077 = 5), operational **12** counting lettered variants (T-050, 051, 052, 053a/b/c, 054, 070, 071, 072a/b, 078) or 9 base IDs, benchmark 4.
  The sum 57 is right only by coincidence (16+11 vs 15+12). `.checkpoints/state.json` phases.2 says "tests specified (53)"; the distinct base IDs number 54 and 57 with variants.
  Why it blocks: S-003 "Done when" and the T-ID evidence lists cannot be checked against a count. Fix: state "54 base IDs, 57 with lettered variants" and fix the category split in PLAN:10 and state.json.

- **CR-302 [minor] TRACEABILITY omits T-078 and S-025.**
  plan/TRACEABILITY.md:19 (file line 19) "Every test T-001..T-077 in tests/SPEC.md appears in one of the two tables." SPEC also defines T-078 (SPEC:79), which appears in neither table. SC-1 (line 7) lists T-025 and
  SC-2 lists T-073..T-075 but their step lists stop at S-024; T-025 and T-078 are evidence of S-025. SC-4 lists only S-010 although T-023 is S-018 evidence.
  Why it blocks: S-033 requires every row `met`; a row whose step list is wrong cannot be checked. Fix: add T-078 (NFR-5, SC-1), S-025 to SC-1/SC-2/NFR-5, S-018 to SC-4; say "T-001..T-078".

- **CR-303 [minor] HANDOFF.md is stale against PLAN.md.**
  HANDOFF.md:3 "PLAN v3.1 — S-002 amendments applied; awaiting independent re-review (S-002 round 2)". PLAN.md:3 says v3.2, awaiting run 3. HANDOFF:12 and PLAN.md:14 point to a "v1→v2→v3→v3.1 change log"; the current
  version is v3.2. state.json phase 3 still says "plan v3.1 constructed; cold read round 2 pending". Why: the first file an implementer reads gives the wrong phase. Fix: update all four to v3.2/run 3.

- **CR-304 [major] Checkpoint keys named by steps are not in the checkpoint schema.**
  PROTOCOL.md:24-26 lists the keys. Steps use others: S-005 `oracle.mode` (PLAN:123; the schema has only `oracle.manifest`), S-010 "F1 values" (PLAN:233), S-021 "steps.S-021 + last passing SNG section" (PLAN:312),
  S-022 "list of ported modules" (PLAN:331). No step writes `gates.G-001` although S-010 carries G-001 (the schema allows it). Why: "write the checkpoint" has no defined shape for these.
  Fix: extend the schema line with `oracle.mode`, `benchmark.f1`, `steps.S-021.notes` (free text) etc., or say those go in `steps.<id>.notes`.

## S-003 / test infrastructure

- **CR-305 [major] Generated fixtures are both committed and not committed.**
  PLAN.md:135 "`make_fixtures.py` (seed 0; committed outputs under `tests/fixtures/generated/`)". tests/SPEC.md:5 "fixtures are generated deterministically ... **committed**, and hashed", then SPEC:11
  "Generated audio is **not committed** ... `make_fixtures.py` renders it at test time into a tmp dir". PLAN S-030 step 3 (PLAN:392) renders into `out/fixtures/`.
  Reading A: audio is committed under `tests/fixtures/generated/` and hashed. Reading B: only small non-audio fixtures (e.g. `events_raw.json`) are committed, audio is rendered per test. Fix: pick B, state which
  files go in `tests/fixtures/generated/`, and remove "committed outputs" from S-003 action 2 or restrict it to non-audio.

- **CR-306 [major] S-003 stubs do not cover everything the frozen tests import, so "zero collection errors" cannot hold.**
  PLAN.md:134 "Create `a2rs/` with every interface in D-002 raising NotImplementedError". Tests also import: `benchmark.check_tuning_log` from `scripts/benchmark.py` (SPEC:87, SCHEMAS:22), `scripts/wwise_selftest.py` (T-076, SPEC:65),
  `provenance.collect()` (T-072a; D-002 has no signature for it), `_testing.bnk.parse`, `_testing.sng.compare_sections`, `_testing.arrangement.read_fretnotes` (SPEC:42,58,59), the vendored `Song.parse/Song.build` (covered by the
  stub `__init__`), `io.atomic_write` (listed). `scripts/*` is not a package, so `import benchmark` needs a path rule. Fix: list the extra stubs in S-003 action 1 (with `scripts/benchmark.py` importable via a
  `conftest.py` sys.path rule or by moving the checker into `a2rs/`), and give `provenance.collect` a signature in D-002.

- **CR-307 [major] `a2rs/_testing.py` has no owning step and its API is undefined.**
  DECISIONS.md:81 names `bnk.parse`, `sng.compare_sections`, `arrangement.read_fretnotes`, "psarc entry reader" as internal helpers; tests call `_testing.arrangement.read_fretnotes` (SPEC:42), i.e. an attribute on a
  single-file module. No step's Outputs lists `a2rs/_testing.py`; no signature or return type is given. Specifically T-024 compares "an identical `FretNote` list ... compared as JSON" after reading back from XML,
  but XML cannot carry `velocity` or `bend_cents` (only time, fret, string, sustain), so a `FretNote` read from XML cannot equal the original. Which fields are compared? Fix: define the module layout (`_testing.arrangement`
  as a class/namespace), signatures, the compared field subset (onset, offset, string, fret, midi), and assign the file to S-003 (stubs) and the implementing steps (S-017/S-021/S-022).

- **CR-308 [minor] S-003 red run: Wwise-host tests "skipped" versus T-076 "also with a fake WwiseConsole in CI".**
  PLAN.md:139 "dataset and Wwise-host tests skipped"; SPEC:65 T-076 runs on developer hosts *and* with a fake console in CI; S-023 "Done when: T-050 and T-076 green with the fake console" (PLAN:348).
  Is T-076 skipped or red in S-003? Fix: say the fake-console variant is a normal test (red in S-003) and only the real-host variant carries a skip marker, and name the marker.

- **CR-309 [minor] T-054 and T-068 are "CI jobs" but also appear in the pytest red-run evidence.**
  PLAN.md:139 "T-001..T-078 ... (red; T-054, T-068 are CI jobs ...)". Are they pytest functions (frozen, hashed) or only workflow steps (`crosscheck.yml`, `audit`, created in S-024 and therefore not in `FROZEN_MANIFEST`)?
  S-024 outputs list only `crosscheck.yml` and `check.js` (PLAN:362), not the `audit` job file. Fix: state where each lives, whether it is frozen, and add the audit workflow to S-024 Outputs.

## Oracles, fixtures, paths

- **CR-310 [major] The per-case inputs and IDs of the oracle packages have no committed location, and `ids.json` holds one case.**
  T-066 (SPEC:58) rebuilds each oracle package case with "the `BnkIds` from `tests/oracle/ids.json`". D-020 (DECISIONS:391) and SCHEMAS:26 define a single `ids.json` with one `main`, one `preview`, one `persistent_id`,
  one `master_id`, but there are three package cases (`flat_guitar`, `flat_bass`, `flat_capo2`), each with its own random IDs. Also T-066/T-073/T-074 need a `Project` object per case (Meta, ArrangementInput tone path,
  `wem_main`, `wem_preview`, `volume_main`, `volume_preview`), yet the committed oracle outputs (D-020) are SNG, unpacked package entries, ids and volatile fields only; no per-case project JSON, tone file or volume
  value is listed, and no loader from the project JSON field set to `Project` (D-002) exists. Fix: `tests/oracle/ids.json` keyed by case (`{"flat_guitar": {...}}`), commit `tests/oracle/package/<case>/project.json` plus tone files
  (inputs to the generator), and define `Project.from_json` (or a `_testing` loader) and where volumes come from.

- **CR-311 [major] Paths under `tests/fixtures/rsnet/` are used inconsistently.**
  PLAN.md:112 says fixtures are extracted to `tests/fixtures/rsnet/<path from the upstream repo root>`, "`tests/…` and `src/…` prefixes kept", and then lists shorthand names (`PSARC.Tests/test_p.psarc`, `IntegrationTests/project/...`). Other
  files use other forms: S-017 input `tests/fixtures/rsnet/IntegrationTests/project` (PLAN:242), S-023 input `tests/fixtures/rsnet/wwise20*.zip` (PLAN:341; the S-005 layout puts them under `src/Rocksmith2014.Audio/Wwise/`, so
  that glob matches nothing), D-009a `tests/fixtures/rsnet/integration_project.json` (not under the upstream-path rule; committed by S-001), the S5 hash list uses `Rocksmith2014.Conversion.Tests/instrumental.xml`. Tests,
  `make_oracle_xml.py` and `tools/gen_oracles` will each hardcode a path. Fix: add a table of final repo paths (one row per fixture) to S-005 and make S-017/S-023/D-009a/SPEC use it.

- **CR-312 [minor] Default tone files are "copied verbatim" and compared "byte-for-byte" but the source is a sub-object of a larger JSON.**
  D-009a (DECISIONS:226-231) copies gear lists from `integration_project.json` (`Tones[].GearList`-like objects named `guitar`/`bass`) into `default_tone_{guitar,bass}.json`; T-029 (SPEC:46) asserts "equals the fixture gear lists
  byte-for-byte". What is the file's top-level shape (the whole tone object with Name/Key, or the gear list only), indent, key order? Which keys does `Tone_A` rename (key becomes `<dlc_key lower>_<instrument>`)?
  Fix: define the file shape and make T-029 compare parsed JSON equality of the named sub-object.

## Pipeline semantics

- **CR-313 [blocking] `songLength` comes from the WEM header, so every case that pairs a short WEM with a longer chart fails validation.**
  D-011 (DECISIONS:274): with `--audio-wem` the duration is read from the WEM header; `--audio-length` is only a cross-check. D-009: `songLength` = audio length incl. lead-in; E011 NoteAfterSongEnd and E008 are errors.
  S-032 (PLAN:420) runs T-070 on a **4-minute** synthetic fixture with "the BWV0573 WEM stub" (42.48 s); S-030 step 2 (PLAN:391) builds synthetic guitar/bass with the BWV0573 WEM and "`--audio-length` cross-check off".
  With a 42.48 s WEM, notes after 42.48 s raise E011 (exit 10), and the pipeline assertion "WAV duration (incl. lead-in) = songLength ± 0.5 s" (S-025, T-078, SPEC:79) fails by minutes. "Cross-check off" is also meaningless:
  the cross-check only runs when `--audio-length` is passed. Reading A: `--audio-length` overrides the header for `songLength`. Reading B: add a flag (e.g. `--no-length-check`) and a rule for `songLength`.
  Reading C: the 4-min fixture's notes must stay within 42 s (then T-070 is not a 4-minute test). Fix: pick one, state which assertion each case disables, and give the synthetic fixtures an explicit duration.

- **CR-314 [major] T-025's `events_raw.json` would be discarded by the D-013 cache rule.**
  SPEC:43 runs `--resume-from transcribe` "with the committed synthetic `events_raw.json`". D-013 (DECISIONS:325-326): "changed audio hash or params hash → cache ignored, stages re-run". `work/<slug>/` contains a slug that includes the audio SHA
  (D-002), and there is no `state.json` for a committed file, so the cache is absent/mismatched and transcription would run on organ audio. Also `--resume-from transcribe` is described as using "`model_output`/`events_raw.json`"
  without saying which has priority. Fix: define where the test places the file (`<work>/<slug>/events_raw.json` plus a `state.json` with matching hashes written by the test helper, or a flag `--events-json PATH`), and state precedence.

- **CR-315 [major] Resume behaviour, stage names and `pipeline.run` arguments are undefined.**
  T-051 (SPEC:72) "rerun → resumes from `work/<slug>/state.json`" with no flag; D-013/S-019 only describe an explicit `--resume-from`. Does a plain rerun auto-resume, ignore the work dir, or fail?
  Fault hook names: only `"transcribe:start"`, `"transcribe:done"`, `…` (DECISIONS:82); T-078 uses `package:start`; S-019 mentions a "stage list" without giving it. `pipeline.run(args, fault_hook)` (DECISIONS:105)
  has no type for `args` (argparse Namespace, dataclass, dict?) although T-051/T-078 call it directly; `os._exit` needs a subprocess, which cannot pass a hook through `cli.main(argv)`.
  Fix: list the stage names in order, define `RunArgs`, and say a rerun with a work dir whose `state.json` hashes match resumes automatically (or requires `--resume-from`).

- **CR-316 [major] `clean.run` cannot raise the `--strict` RangeError asserted by T-032, and the dropped fraction has no denominator.**
  T-032 (SPEC:33) "5 % with `--strict` → `RangeError`" is a unit test of the clean stage; the signature (DECISIONS:92) is `run(events, instrument, tuning, max_fret, capo, auto_tuning, params)` with no `strict` argument and `CleanResult`
  has `warnings` but the RangeError thresholds (D-007:186) are described for the whole run. D-006a adds `dropped_early` to "the dropped fraction"; D-013 adds fretmap drops. The denominator (events after merge? raw events?) and the
  stage that raises (clean vs pipeline, with the combined count) are not stated. Fix: add `strict: bool = False` to `clean.run`, define `dropped_fraction = dropped / n_events_after_min_duration` (or other), and say the pipeline
  recomputes the combined fraction from clean + early + fretmap drops and raises there.

- **CR-317 [minor] Exit 5 and the tuning flags have no stated trigger.**
  D-011 lists "5 no notes" with no condition (zero events after transcription? after cleaning? after lead-in drop?). `--auto-tuning` and an explicit `--tuning` are both allowed (D-007: AUTO_TUNING_ORDER) with no precedence
  (does `--tuning D --auto-tuning` re-pick?). Fix: one sentence each.

- **CR-318 [major] `arrangement.build(fretted, ...)` has an undefined `fretted` type and misses inputs D-009 needs.**
  DECISIONS:97 signature `(fretted, grid, tuning, capo, meta, song_length) -> ET.Element`. `fretted` is not typed: `list[FretNote]` (chord grouping then must be recomputed) or `FretResult.groups`
  (`list[list[FretNote]]`)? D-009 needs chord boundaries (chordTemplates, handShapes), `--max-fret` (ignore for frets 23-24; the note's fret alone gives it, but E004 uses max_fret) and tone/`tonebase` naming
  (D-009a says a single `Tone_A`, but D-009 never says what the XML `tonebase`/`tones` elements hold; the manifest tone key `<dlc_key lower>_<guitar|bass>` is a different string). Fix: type `fretted` as
  `list[list[FretNote]]`, add `max_fret`, and list the tone elements to write.

- **CR-319 [minor] Anchor "window" is circular.**
  D-009 (DECISIONS:210-212): a new anchor is placed when a note "falls outside the current window"; `width = max(4, span + 1)` where span "is the largest chord/run span within the window". The window is
  `[anchor.fret, anchor.fret + width − 1]`, which depends on the width being defined. "Run" is undefined. Reading A: span over notes in `[t, t + 1 beat]` (the same set that fixes `fret`). Reading B: span over all notes
  until the next anchor. Fix: define span as max−min fret over fretted notes in `[t, t + 1 beat]`.

- **CR-320 [minor] S-013 is told to implement D-006a, which lives elsewhere.**
  PLAN.md:183 "S-013 Actions: implement D-006 and D-006a", Outputs only `a2rs/beats.py`, evidence T-017/T-018. `apply_lead_in` is `a2rs.pipeline` (D-002) and T-027 is S-018 evidence (PLAN:262).
  Which step writes the lead-in function and the backwards grid extension (`BeatGrid.lead_in` is "0 here")? Fix: S-013 implements D-006 only, and S-018 owns D-006a (as the evidence lists already suggest).

- **CR-321 [minor] D-005 frequency range ignores the capo; D-006 x/8 beat units cannot be produced.**
  DECISIONS:141 "derived: lowest open string − 2 semitones … (open string + max_fret) + 2 semitones" and "computed from the tuning, `--max-fret` and `--capo`", but the formula has no capo term, and basic-pitch takes Hz
  (MIDI→Hz with A4 = 440 is not said). D-006:158-159 defines the beat unit for x/8 signatures as dotted quarter or eighth, but `librosa.beat_track` returns quarter-ish beats; how dotted-quarter beats are derived is not given.
  Fix: add the capo term (+capo to both ends) and either drop x/8 support or define grouping of detected beats.

- **CR-322 [minor] Fret mapping constants and cost are implicit.**
  D-008 (DECISIONS:194) refers to `max_span` (guitar 4, bass 4) but `fretmap.solve` has no such parameter and T-012 (SPEC:22) tests "≤ max_span". T-013 (SPEC:23) compares `FretResult.total_cost` against "every enumerated
  assignment" so the test must reimplement the cost; whether `total_cost` includes the first group's state cost, dropped-note penalty, and the open-string term is spelled out only in prose. Fix: export `MAX_SPAN` and a
  `cost_of(assignment_sequence, weights)` helper (internal `_testing`), and state that `total_cost` = sum of state costs + transition costs, with no drop penalty.

## Benchmark and schemas

- **CR-323 [major] `results/benchmark.json` (SCHEMAS) lacks fields that T-041/T-043/D-012 require.**
  SPEC:88 T-041 requires "dataset hashes"; D-012 requires citations "in `results/benchmark.json`" (DECISIONS:313) and a result for the string/fret agreement on "GuitarSet and EGSet12 labels" (line 306). SCHEMAS:19-20 has neither a
  dataset-hash field nor a `citations` field, and `string_fret_agreement` appears once at guitar level (which set?). T-043 also wants EGSet12 "labelled held-out" but only the upper bound has a `label`. `n_notes` for the Slakh/EGSet12
  results lacks the "with/without exclusions at 50 and 100 ms" fields beyond `f1_with_exclusions`, `f1_at_100ms`. Fix: add `datasets_sha256`, `citations:[str]`, `string_fret_agreement:{guitarset, egset12}`, `label` on `heldout`.

- **CR-324 [major] T-040 asserts behaviours (cache keys, micro-average) that no interface exposes.**
  SPEC:87 T-040 checks "cache keys include the lock hash; micro-average computed from summed `match_notes` counts". Only `benchmark.check_tuning_log` is defined (SCHEMAS:22). A frozen test cannot assert a cache key or an
  averaging method without a named function (`cache_key(path, lock_hash)`, `micro_f1(counts)`). Also T-040..T-043 are `datasets`-marked and skipped without data, so the checks that need no data are never run in S-003 (red) or CI.
  Fix: name two pure functions in SCHEMAS (`benchmark.cache_key`, `benchmark.micro_f1`) and mark only the dataset-reading assertions with `datasets`.

- **CR-325 [minor] `final_runs` run count and the CI check have no owner.**
  D-012 (DECISIONS:291) "CI checks that the count equals the log length"; no step creates that check (S-004's CI is imports; S-003's freeze.yml is a hash check; S-010 outputs no workflow). Also `--final --instrument both`
  appends one entry per instrument (SCHEMAS:17 has `instrument` per run): is that one run or two for "run count 2" at G-001? Fix: name the workflow (S-010 adds `.github/workflows/results.yml`) and define n = number of `--final` invocations.

- **CR-326 [minor] (human) S-010 has no rule for unreachable GuitarSet or EGSet12 data.**
  PLAN.md:234 handles only "Slakh unreachable". The agent sandbox already blocks .NET hosts (D-020:394); whether Zenodo hosts are reachable is not stated. If GuitarSet or EGSet12 cannot be fetched, S-010 has no failure path.
  Fix: add "dataset host unreachable → BLOCKED(human) with the allowlist to request" like S-005.

- **CR-327 [minor] G-001 rules R4-R6 and D-012's suggested reading differ.**
  DECISIONS:419-421 R4/R5/R6 use "F1" (point estimate) alone; D-012:293 suggests `proceed` only if the point estimate ≥ 0.70 **and** the CI lower bound ≥ 0.50; R4 says "evaluate an alternative model", which is not one of the G-001
  options (GATES:38: proceed / ship-with-documented-accuracy / iterate / stop). Fix: make R4-R6 refer to the D-012 reading and map "alternative model" to `iterate`.

## Interfaces and tests (DECISIONS vs SPEC)

- **CR-328 [minor] S-017 lists W001-W003 but D-018 defines W004 too.**
  PLAN.md:249 "Implement the D-018 validator with codes E001–E013, W001–W003"; DECISIONS:362 adds "W004 EbeatAfterSongLength (warning; the lead fixture has one)". Whether W004 is implemented (and tested by T-026,
  SPEC:44, which only mentions E-codes) is unclear. Fix: "E001-E013, W001-W004".

- **CR-329 [minor] Metadata sanitising (T-053a) has no rule.**
  SPEC:74 "Path traversal in metadata (`--title ../../x`) sanitised". D-010a defines the key and D-002 the slug, but not what `--title ../../x` becomes in the manifest or filenames, nor what the 5-30 key regex does to `--dlc-key`
  errors (exit 2?). The frozen test needs an expected value. Fix: define `sanitise(s)` (e.g. strip path separators and control characters, collapse `..`) and the exit code for a bad `--dlc-key`.

- **CR-330 [minor] Provenance inputs have no producer.**
  D-014 (DECISIONS:332) reads `a2rs/_build_info.json` "written at build time" and `VENDORED.md`; no step creates `_build_info.json` (no builder, format or keys), and the `VENDORED.md` format (S-020, PLAN:293) is not defined, so
  `provenance.collect` cannot parse it. `provenance.collect()` has no signature (T-072a, SPEC:81) and `a2rs/params.json` has no loader that turns the `guitar`/`bass` section into `TranscribeParams`.
  Fix: define the two small file formats, the writer step (S-004 or S-011), `collect(cli_args: dict) -> dict` and `params.load(instrument) -> TranscribeParams`.

- **CR-331 [minor] `verify` failure signalling has two mechanisms.**
  D-002 has `VerifyError` (exit 14) and `VerifyReport(ok, checks)`; T-053c (SPEC:76) "verify refuses an entry > 512 MB". Does `verify.run` raise `VerifyError` or return `ok=False` with a failed check? Which for a corrupt PSARC
  (T-060)? The CLI exit 14 follows which? Fix: "`run` returns a report; the CLI maps `ok=False` to exit 14; `VerifyError` is raised only for unreadable input".

- **CR-332 [minor] PersistentID format.**
  D-010a (DECISIONS:258) "`uuid4()` upper-case hex": 32 hex digits, or 36 with dashes? T-075 and the manifest both depend on it; SCHEMAS:26 says `persistent_id: str`. Fix: "`uuid4().hex.upper()`".

- **CR-333 [minor] S-030 real-audio case lacks the options needed for an organ piece.**
  PLAN.md:390 builds BWV0573 with `--audio-wem BWV0573_wwise.wem --drop-early-notes` and chooses between bass and guitar "by dropped fraction ≤ 10 %". Beat detection may raise exit 3 (no `--bpm`/`--first-beat` given although T-025 supplies both),
  density may exceed 25 notes/s (exit 7, `--force` not mentioned), and the range may need `--tuning`/`--auto-tuning`. The only decision rule is the dropped fraction. Fix: list the flags tried in order and say what to do on exit 3/7
  (use the T-025 `--bpm 120 --first-beat 0`? `--force`?), recording them in `results/e2e.json`.

## Counting result

Total items: **33** (CR-301 .. CR-333). Tally by severity: blocking 1 (313); major 13 (301, 304, 305, 306, 307, 310, 311, 314, 315, 316, 318, 323, 324); minor 19 (302, 303, 308, 309, 312, 317, 319, 320, 321, 322, 325, 326, 327, 328, 329, 330, 331, 332, 333). **1 + 13 + 19 = 33.**

Not repeated (already in COLD_READ.md passes 1-2 or MECHANICAL_CHECK.md): lead-in formula, BnkIds split, E013 argument, SNG oracle scope, `bend_cents` time base, `--bpm` precedence, THIRD_PARTY/SECURITY creation order (MC-205/206), PATCHES.md path (MC-207).
