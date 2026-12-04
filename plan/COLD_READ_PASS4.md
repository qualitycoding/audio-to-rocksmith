# Cold read, pass 4 (plan v3.3, branch review/plan-v3)

Reviewer: fresh-context, repo-only. Read: PROTOCOL, PLAN, DECISIONS (D-023 authoritative), tests/SPEC, SCHEMAS, HANDOFF, GATES, TRACEABILITY (plus ENVIRONMENT, GATE_LOG, state.json, tests/fixtures/rsnet/integration_project.json for spot checks).
Items already fixed in D-023 are not repeated. Line numbers refer to the files as they stand. "Two readings" are given inside the *why* where relevant.

**Total: 40 items (blocking 9, major 23, minor 8).**

Checked and found consistent: test counts (54 base / 57 with variants; unit 17, integration 9, package/oracle 15, operational 12, benchmark 4), step count 25, gate count 3, every test ID appears in TRACEABILITY.

---

## CR-401 [blocking] T-032 "5 % with --strict" contradicts D-023 item 15 and D-007
- tests/SPEC.md:33 "dropped fraction 5 % → warning only, 15 % → `RangeError`; 5 % with `--strict` → `RangeError`"; DECISIONS.md:449 (item 15) "raises `RangeError` when `dropped/n_events_after_min_duration > 0.05` with `strict`"; DECISIONS.md:189 "or above 1 % with `--strict`".
- Why it blocks: three different strict thresholds (1 % in D-007, "> 5 %" in item 15, "5 %" in the frozen test). A fixture at exactly 5 % does not satisfy "> 0.05", so T-032 as written fails against item 15; D-007's 1 % reading makes a 1–5 % strict case raise, which T-032 does not test. The denominator is also only named in item 15 (D-007 gives none), and the test does not say how "5 %" is constructed.
- Fix: pick one rule (suggest: strict raises at `>= 0.05`, or change the test to 6 %), delete the "1 %" strict clause from D-007, state the denominator in D-007 and in T-032 (e.g. "5 of 100 events after min-duration").

## CR-402 [blocking] T-025 command line uses both `--resume-from transcribe` and `--events-json`; D-023 item 12 says frozen tests do not use `--resume-from`
- tests/SPEC.md:43; DECISIONS.md:340 (D-015 "via `--resume-from transcribe`"); DECISIONS.md:446 (item 12 "the `--resume-from` cache rule (D-013) is unchanged and not used by frozen tests"); DECISIONS.md:447 (item 13 "`--resume-from` ... requires matching audio hash").
- Why it blocks: T-025 is frozen. Reading A: `--events-json` replaces the cache and `--resume-from transcribe` is redundant (then drop it from the test). Reading B: both are given and `--resume-from transcribe` must find a prior `state.json`/matching audio hash in a fresh work dir, which does not exist, so it must either fail or be ignored. T-024 legitimately uses `--resume-from xml`, so "not used by frozen tests" is also false.
- Fix: decide the combination, edit SPEC T-025, D-015 and item 12 so they say the same thing, and define behaviour of `--resume-from transcribe` + `--events-json` on an empty work dir.

## CR-403 [blocking] `apply_lead_in` cannot return what T-027 and the pipeline need; `audio_mode` has no defined values
- DECISIONS.md:69 `LeadIn: pad_s, offset_s, dropped_early, grid`; :96 `apply_lead_in(grid, events, audio_mode, audio_offset=0.0, drop_early=False) -> LeadIn`; :171-175 (D-006a "every event, beat and `--first-beat` time shifts by P"; early notes dropped); tests/SPEC.md:30.
- Why it blocks: (1) the shifted/filtered events are not in `LeadIn`, so the caller and T-027(b) ("early notes dropped and counted") cannot obtain them; (2) `audio_mode` is an untyped parameter whose values ("wwise" / "wem"?) a frozen test must pass; (3) the function takes no `first_beat` though D-006a shifts it; (4) it is unspecified whether `audio_offset` shifts events, the grid, or both.
- Fix: add `events: list[NoteEvent]` to `LeadIn`, define `audio_mode: Literal["wwise","wem"]`, state exactly what `audio_offset` shifts, and drop `--first-beat` from the shifted list (the grid already carries it).

## CR-404 [blocking] No module path is given for any D-002 dataclass, `Meta`, `Tuning`, `TUNINGS`, `RunArgs`, or error classes
- DECISIONS.md:22-78, :86-88; PLAN.md:137 (S-003 "every interface in D-002"), :157 (S-011 outputs `a2rs/errors.py`), :282 (`a2rs/state.py`).
- Why it blocks: frozen tests import `NoteEvent`, `FretNote`, `BeatGrid`, `InputError`, `Project`, `RunArgs` etc. at S-003 and cannot be edited afterwards, but only the function table names modules (`a2rs.audio.load`). `errors.py` is an output of S-011 although S-003 must already provide the stubs. `params.load` and `RunArgs` homes are also unnamed.
- Fix: add a table "type -> module" to D-002 (e.g. `a2rs.types`, `a2rs.errors`, `a2rs.params`, `a2rs.pipeline.RunArgs`) and have S-003 create `errors.py`.

## CR-405 [blocking] `ArrangementInput` as amended by D-023 item 7 is not a valid dataclass and has undefined values
- DECISIONS.md:63-64 and :440 (`scroll_speed: float = 1.3`, `priority: int = 0`, then `route_mask: int` with no default); :439 ("`project.json` holds exactly the a2rs default values for every field in item 7").
- Why it blocks: a non-default field after defaulted ones raises `TypeError` at import, so every stub import fails (breaks "0 collection errors"). Also `route_mask`, `persistent_id`, `master_id` have no default yet item 6 says project.json holds defaults for all of item 7. The values are not stated anywhere in the plan (they exist only in `integration_project.json`: `RouteMask` 1 for lead, 4 for bass).
- Fix: give the field order, state `route_mask` = 1 (guitar) / 4 (bass) and that persistent/master IDs are caller-supplied (not "defaults"), and reword item 6 accordingly.

## CR-406 [blocking] `provenance.lock_sha256` has no source
- SCHEMAS.md:66-67 (`lock_sha256` required str); DECISIONS.md:334 ("git commit and lock hash come from `a2rs/_build_info.json`"); DECISIONS.md:457 and SCHEMAS.md:91 (`_build_info.json = {"git_commit", "built_utc"}`).
- Why it blocks: the file has no lock-hash key, only the commit is allowed to be `"unknown"`. T-072a ("every D-014 field") and the transcription cache key (D-002 :93 "lock hash") cannot be implemented. Reading A: add `lock_sha256` to `_build_info.json`. Reading B: compute from `requirements-<os>.lock` at runtime (not present in an installed wheel).
- Fix: add `lock_sha256` to `_build_info.json` (written by S-004's packaging config) and define the value when the file is absent.

## CR-407 [blocking] S-010 requires T-023 (pipeline) and a clean `pytest -q`, but S-010 runs before the pipeline exists
- PLAN.md:225 and DECISIONS.md:466 (item 31: "T-023 is a hard constraint in the tuning grid ... S-010 runs `pytest -q` before writing `params.json`"); PLAN.md:228 (S-010 depends on S-012, S-013, S-016 only); PLAN.md:261-269 (T-023 is evidence of S-018, which depends on S-017).
- Why it blocks: at S-010 time `pipeline`, `arrangement`, `apply_lead_in` are stubs, so T-023 raises `NotImplementedError` and `pytest -q` (whole suite) is red by design until S-033. The step cannot satisfy its own instruction. The execution order in the step list also puts S-010 before S-017/S-018.
- Fix: either make S-010 depend on S-018 (and place G-001 after it), or restrict the constraint to "synthetic F1 of `clean.run` output" and replace `pytest -q` by `pytest -q tests/... -k T-023` with defined content.

## CR-408 [blocking] S-013 Actions still tell the implementer to implement D-006a
- PLAN.md:182 (header "implements D-006 only (D-006a is S-018)") vs PLAN.md:188 "Actions: implement D-006 and D-006a."; DECISIONS.md:451 (item 17 "S-013 implements D-006 only"); DECISIONS.md:160-161 (D-006 step 6 still has the x/8 dotted-quarter rule that item 18 removes).
- Why it blocks: the step's own action list contradicts its header; an implementer following the Actions line builds `apply_lead_in` in S-013 where T-027 cannot be reasoned about and S-018 will redo it. The x/8 rule in D-006 contradicts item 18 (item 18 wins, but D-006 is where S-013's author reads).
- Fix: edit the Action line to "implement D-006 only"; delete the x/8 clause from D-006 step 6.

## CR-409 [blocking] `oracle.mode` values disagree
- PROTOCOL.md:25 (`oracle.mode` = `pending|exact|structural`); PLAN.md:121 (S-005 writes `"generated"` or `"structural"`); DECISIONS.md:395-396.
- Why it blocks: S-003 and later steps branch on the mode ("or the structural-mode inputs", D-020); `generated` is not in the allowed set and `exact` is never written.
- Fix: use `exact` (or `generated`) consistently in PROTOCOL, PLAN S-005 and D-020.

## CR-410 [major] D-006/T-019: the 31 ms "not grouped" case is grouped by the strum extension
- DECISIONS.md:237-238 ("accepts onsets up to `strum_max` (80 ms) after its first onset when pitches are strictly monotone ... each gap ≤ 40 ms"); tests/SPEC.md:29 ("onsets 30 ms apart grouped (inclusive), 31 ms apart not").
- Why it blocks: two onsets of different pitch are trivially monotone and 31 ms ≤ 40 ms, so the strum rule joins them, contradicting the test. Reading A: strum needs ≥ 3 onsets; reading B: the test pair has equal pitch. Neither is stated.
- Fix: state the minimum onset count for strum extension (or the pitches of the T-019 pair) in D-009b and SPEC.

## CR-411 [major] `--resume`/auto-resume hash scope is undefined
- DECISIONS.md:447 (item 13 "when the `state.json` audio and params hashes match"); SCHEMAS.md:89 (`params_sha256`); DECISIONS.md:328.
- Why it blocks: "params" could be `params.json` bytes, `TranscribeParams`, or all CLI args. If only the first, rerunning in the same `--work` with a changed `--tuning`, `--capo`, `--bpm`, `--max-fret` silently reuses stale `arrangement.xml`; T-051/T-078 do not catch it. Also which stages are re-run after a partial mismatch, and the exit code when `--resume-from` is forced with a mismatching audio hash, are unspecified.
- Fix: define `params_sha256` as SHA-256 of canonical JSON of (params.json values + all CLI parameters that affect output), and say which stage a given change invalidates.

## CR-412 [major] Output file name `out/<song>_p.psarc` is undefined
- DECISIONS.md:14, :247; tests/SPEC.md:43, :79; PLAN.md:385.
- Why it blocks: T-025/T-078 look for "a `_p.psarc`"; `<song>` could be title, slug, DLC key, or stem name, and Rocksmith needs a lower-case, stable name. `a2rs verify out/<song>_p.psarc` in D-001 needs it too.
- Fix: define `<song>` (suggest `<dlc_key lower>`) and state what `pipeline.run` returns.

## CR-413 [major] `tests/expected/psarc_entries_*.json` has no defined format
- PLAN.md:121 (S-005 action 5); tests/SPEC.md:53 ("key/arrangement names substituted"); DECISIONS.md:250.
- Why it blocks: S-005 (an Opus + human step) writes the files, S-003 writes T-061, S-022/S-024 satisfy it; the placeholder tokens for the key and arrangement name and the list-vs-dict structure are unspecified, so three parties will invent three shapes.
- Fix: add a schema to SCHEMAS.md (e.g. `{"entries":[ "audio/windows/<fileid>.wem", "songs/bin/generic/<key>_<arr>.sng", ...]}` with `<key>`, `<arr>`, `<fileid>` tokens).

## CR-414 [major] T-067 says 7 oracle XMLs; D-020/D-023 define 8 (and T-026 lists 3 fixtures where D-023 says 4)
- tests/SPEC.md:59 "each of the 7 oracle XMLs"; DECISIONS.md:384 (4 SNG-only + 3 package = 7) plus :442 (item 9 adds `fix_ms`, so 8); tests/SPEC.md:44 (T-026 names `instrumental.xml`, `arr_lead_RS2.xml`, `arr_bass_RS2.xml`) vs DECISIONS.md:465 ("the four upstream fixtures", i.e. also `instrumental_capo.xml`).
- Why it blocks: a count assertion in a frozen test must match the generated oracle set; the case-to-fixture mapping (`fix_lead` = `arr_lead_RS2.xml`, `fix_bass` = `arr_bass_RS2.xml`) is only implied by names.
- Fix: say 8 in SPEC T-067 and D-020, list T-026's four fixtures, and add the case→source-file table to D-020.

## CR-415 [major] Validator scope for upstream fixtures: E001–E009 (SPEC/D-018) vs "0 E-codes" (D-023 item 30)
- tests/SPEC.md:44, DECISIONS.md:363 ("checked for E001–E009 only") vs DECISIONS.md:465 ("the four upstream fixtures give 0 E-codes").
- Why it blocks: E010–E012 fire on the human-made fixtures by design (D-018 says so), so "0 E-codes" would make T-026 red forever, or require `check` to take a "generated" flag that is not in the signature (D-002 :100).
- Fix: reword item 30 to "0 errors among E001–E009" or add a parameter.

## CR-416 [major] S-032 Actions contradict T-070 / D-023 item 14
- PLAN.md:432 "T-070 on the 4-min synthetic fixture with `--resume-from transcribe` events and the BWV0573 WEM stub (`--audio-length` cross-check off ...)" vs PLAN.md:427 header, tests/SPEC.md:78, DECISIONS.md:448 (real transcription to `arrangement.xml` with `--review`, then a **240 s** stub WEM).
- Why it blocks: the BWV0573 WEM is 42.48 s, so the chart (240 s) and WEM disagree (item 14 forbids this), and "events from `--resume-from transcribe`" skips the very transcription NFR-1 measures. SPEC also says "time and RSS are summed", which is meaningless for RSS (peak = max).
- Fix: replace the S-032 Action text with the item-14 procedure; define "time summed, RSS = max of the two phases".

## CR-417 [major] `ArrangementInput.persistent_id/master_id` vs `package.build(persistent_id, master_id)`: two sources
- DECISIONS.md:64, :104, :440 (item 7), :105.
- Why it blocks: which wins when both are given, and what `None` means when `ArrangementInput` already requires them (`persistent_id: str` not optional). `ids.json` also carries `persistent_id`/`master_id` (SCHEMAS.md:86) for the main arrangement; with several arrangements the mapping is unclear.
- Fix: remove the extra `package.build` args or say they override only for the single arrangement; state how `ids.json` populates `ArrangementInput`.

## CR-418 [major] D-010a says E013 for a bad `--dlc-key`; D-023 item 22 says `InputError` (exit 2)
- DECISIONS.md:259 ("`--dlc-key` overrides (same rule, E013)") vs :456 ("invalid `--dlc-key` → `InputError` (2)"); DECISIONS.md:100, :361; tests/SPEC.md:74 (T-053a).
- Why it blocks: E013 is a validation error (exit 10) while item 22 gives exit 2; T-053a and T-026 test different layers. The relation (E013 only as a safety net on XML input?) is not stated.
- Fix: state that E013 is checked by `validate.check` on `--resume-from xml` input only and that CLI validation precedes it with exit 2.

## CR-419 [major] T-003 invariants have no raising mechanism or exception class
- tests/SPEC.md:19 (and :12 "Exceptions asserted by tests are the D-002 error classes"); DECISIONS.md:31-34 (NoteEvent is a plain frozen dataclass; comment says velocity "0..127, 0..1" in one line).
- Why it blocks: a hypothesis test needs to know whether `NoteEvent(onset=1, offset=0.5, ...)` raises, and what. No D-002 error class fits (`InputError` is exit-coded input errors). The velocity range/comment is garbled ("s, s (> onset), 0..127, 0..1" mixes midi and velocity).
- Fix: add `__post_init__` validation raising `ValueError` (or `InputError`), and rewrite the comment as `midi 0..127, velocity 0..1`.

## CR-420 [major] T-023 scoring is under-specified and may fail on non-Linux CI runners
- tests/SPEC.md:41 ("onset+pitch F1 ≥ 0.90 guitar, ≥ 0.85 bass"); DECISIONS.md:462 (item 27: CI `tests` job on all three OS runners incl. CoreML macOS); DECISIONS.md:133.
- Why it blocks: the score stage (clean output vs arrangement XML), tolerances, the synthetic note set and tuning/capo/bpm used are not stated (D-012's 50 ms/50 cents is only for the benchmark). Thresholds were measured with TensorFlow on Linux (S3); on the CoreML/Windows runners the same hard threshold may fail, with no rule (skip? looser?).
- Fix: state stage, tolerances and fixture content; mark T-023 Linux-only or give per-backend thresholds.

## CR-421 [major] `final_runs.log`/`final_runs.json` columns and the "run count" differ between D-012, SCHEMAS and D-023
- DECISIONS.md:293 (log line = UTC time, commit, params SHA, **dataset-hash file SHA**, F1; "count equals the log length"); SCHEMAS.md:77, :90 (no dataset hash in the log; `instrument` column); DECISIONS.md:461 (item 26: `--instrument both` appends two rows = one run; CI checks "rows equal the invocation count").
- Why it blocks: a CI check cannot compare rows to "invocations" without an invocation id. `final_runs.json.runs[].n` repeated for two instrument rows vs "run count" in T-040 is ambiguous; D-012 says the log includes the dataset-hash SHA but the schema row does not.
- Fix: define one row = one instrument evaluation with a shared `n` per invocation; CI check = number of distinct `n` equals `final_runs.json` run count; add the dataset hash column in SCHEMAS.

## CR-422 [major] SCHEMAS `benchmark.guitar.upper_bound` has no `excluded` list but T-042 requires one
- SCHEMAS.md:79-80 (`upper_bound:{... n_excerpts}`); tests/SPEC.md:89 ("GuitarSet 360 = 358 processed + the 2 pre-excluded ... listed").
- Why it blocks: T-042 must read the two excluded excerpts and their reasons from `benchmark.json`; the schema offers no field for them. Also `n_excerpts` may mean 358 or 360.
- Fix: add `excluded:[{id, reason}]` and define `n_excerpts` = processed.

## CR-423 [major] Stale fixture paths contradict item 5's "every step uses these paths"
- PLAN.md:248 (S-017 inputs `tests/fixtures/rsnet/IntegrationTests/project`), :348 (S-023 `tests/fixtures/rsnet/wwise20*.zip`), :115-117 (S-005 list with bare names like `IntegrationTests/project/...`); tests/SPEC.md:43 (`BWV0573_wave.wav`, `BWV0573_wwise.wem`); DECISIONS.md:437 (full paths, `.../src/Rocksmith2014.Audio/Wwise/wwise*.zip`).
- Why it blocks: the real upstream directory (e.g. `tests/Rocksmith2014.IntegrationTests/...`) is not written anywhere, and S-017/S-023/SPEC point at paths that will not exist; the "fixture path table" is an S-005 output that the frozen tests (S-003) and the S-017/S-023 inputs refer to by different names.
- Fix: write the table into the plan now (or require S-005 to commit `tests/fixtures/rsnet/PATHS.md` and have every other file reference it), and fix S-017/S-023/SPEC wording.

## CR-424 [major] No rule guarantees ≥ 4 phrase iterations, the fixed-point precondition for package oracles
- DECISIONS.md:218-219 (iterations one per `max(8 bars, ceil(total_bars/90))` from the first note), :382 ("≥ 4 phrase iterations"), :217; PLAN.md:120.
- Why it blocks: a 10-bar stem yields COUNT + 2 default iterations (+ END?). Whether COUNT/END count as iterations is unstated, and `ArrangementImprover` (not ported) would alter such a chart; D-009's "fixed point" claim then fails for short songs without a defined behaviour (pad? shorten `iter`? reject with an error?).
- Fix: state whether COUNT/END count, and the rule for songs yielding < 4 (e.g. shrink `iter` to ceil(bars/4)).

## CR-425 [major] Grid coverage versus `songLength` in T-025
- DECISIONS.md:42 (beats "cover the whole audio"), :448 (item 14: `songLength` = WEM header duration; "every test pairing a stub or real WEM with a chart renders its fixture at the WEM duration"); tests/SPEC.md:43 (uses the *upstream* `BWV0573_wave.wav`, not a rendered fixture); PLAN.md:122 (S-005 records WEM durations only).
- Why it blocks: `beats.grid(audio, ...)` extends to the stem's end, `songLength` is 42.48 s. If the wav's duration differs, `E008/E009/E011`, the END rule and ebeats beyond `songLength` (W004) break; item 14's rule is violated by T-025 itself. The wav's duration is not recorded anywhere.
- Fix: record the wav duration in S-005's S13 spike and state how grid/ebeats are truncated or extended to the WEM duration when they differ.

## CR-426 [major] S-030 failure path ordering and wav/WEM alignment
- PLAN.md:395, :401; DECISIONS.md:464 (item 29 "try bass then guitar with flags in order: none → `--bpm 120 --first-beat 0` → `--force` → `--auto-tuning`"); DECISIONS.md:340.
- Why it blocks: instrument-outer or flag-outer loop? Are flags cumulative? Does `--drop-early-notes` always apply? Step 1 says only "keep the first whose dropped fraction ≤ 10 %" (no flags). Nothing says whether `BWV0573_wwise.wem` starts at the same time as the wav (an `--audio-offset` could be needed); if not, "audio matches the chart" (the G-002 sync check) is unverifiable.
- Fix: write the loop as pseudocode (outer/inner, cumulative or not) and add the wav/WEM start-offset fact to the S13 spike and S-030 step 1.

## CR-427 [major] Post-XML `report.json` fields are referenced but not defined
- PLAN.md:385 ("the post-XML `report.json` fields"); SCHEMAS.md:71-72 (report.json has no WEM/package/verify fields); tests/SPEC.md:82 (T-072b "validate against SCHEMAS.md").
- Why it blocks: S-025 must add fields no document lists; `T-072b`'s validation against prose is also unspecified (no machine schema, ambiguities like `grid.beats` = count or list, `counts.dropped_fraction` duplicated in `quality`).
- Fix: list the post-XML fields (or say "none"), define `grid.beats` as a count, and state the T-072b check as a key/type list in `tests/helpers`.

## CR-428 [major] `VENDORED.md` location differs
- DECISIONS.md:334 (`a2rs/_vendor/rocksmith/VENDORED.md`); DECISIONS.md:457, SCHEMAS.md:91 (`a2rs/_vendor/VENDORED.md`); PLAN.md:299 (S-020 "VENDORED.md" without a path).
- Why it blocks: `provenance.collect` and the S-020 author must agree on one path; also which line supplies the single `vendored_rocksmith_commit` when each line is `<path>: <commit>` (all the same commit? pick `rocksmith/`?).
- Fix: one path; define the field as the commit of the `a2rs/_vendor/rocksmith` line.

## CR-429 [major] `a2rs.validate.check` default `max_fret=24` vs generator default 22, and `--time-signature` handling in `beats.grid`
- DECISIONS.md:100 (`max_fret: int = 24`), :99 (`arrangement.build max_fret=22`), :276; :452 (item 18).
- Why it blocks: a pipeline call that omits `max_fret` validates with 24 while the chart assumes 22, so frets 23–24 pass E004 silently (and per D-009 they would also need `ignore="1"`, which is only specified under `--max-fret 24`). Where does the `x/8 → InputError` check live (`beats.grid(ts=...)` or CLI)? T-018/T-017 do not say.
- Fix: make validate's default 22 or require the argument; state where the x/8 rejection is raised.

## CR-430 [major] D-011 `--first-beat` when it is not on a detected beat
- DECISIONS.md:154-155, :160-161, :164; tests/SPEC.md:27 ("downbeats every 4th beat").
- Why it blocks: "downbeat from `--first-beat`" with detected (not constant) beats: nearest beat? shift the grid? create a beat at `--first-beat`? T-017 only exercises no-flag cases, so S-013 will invent the rule (and downbeat indices feed COUNT/phrases).
- Fix: define "first downbeat = the grid beat nearest to `--first-beat`" (or insert one).

## CR-431 [major] `a2rs.package.build(..., ids)`/work-dir ID reuse: `ids.json` not in the work-dir layout; slug rule is partial
- DECISIONS.md:111-113 (layout lacks `ids.json`, which :261 and SCHEMAS.md:86 place in the work dir), :113 ("lowercase `[a-z0-9_]` of the title": drop or replace other characters? what if the result is empty?).
- Why it blocks: the layout is the interface for `--work`; two implementers will disagree on the slug for "Björk – Army of Me", and T-051/T-078 rerun against `work/<slug>/`.
- Fix: add `ids.json` to the layout, state "non-matching characters replaced by `_`, runs collapsed, then truncated".

## CR-432 [major] D-013/D-023: what `notes.mid` contains and when it is written
- DECISIONS.md:326-327, :111-112; PLAN.md:267; tests/SPEC.md:42.
- Why it blocks: notes.mid = cleaned events or fretted notes (with capo, tuning, lead-in shift)? Tempo map "= the D-006 grid" before or after the lead-in shift? Unstated, and no test checks it, so any choice passes; the review user will import it against the XML timeline.
- Fix: say "post-lead-in `FretNote` events, tempo map from the shifted grid, GM program 25/33 by instrument".

## CR-433 [minor] T-029 text says byte-for-byte; item 20 says parsed JSON equality of the named sub-object
- tests/SPEC.md:46 vs DECISIONS.md:454. Also the fixture tone has an `IsCustom` field that item 7 (:440) does not list in "the full tone object".
- Fix: change SPEC to "parsed-JSON equality" and say whether `IsCustom` is kept.

## CR-434 [minor] T-054 row text contradicts its own footnote and R7
- tests/SPEC.md:77 ("no high/critical ... or a waiver") vs :95 and DECISIONS.md:462 ("zero un-waived advisories of any severity"); DECISIONS.md:423 (R7: high/critical only).
- Fix: update the row and R7 to the item-27 rule.

## CR-435 [minor] S-017 body lists W001–W003 only
- PLAN.md:252 vs PLAN.md:244 and DECISIONS.md:465 (W001–W004).
- Fix: change to W001–W004.

## CR-436 [minor] S-024: header mentions `audit.yml` and `package-lock.json`, Outputs omit them; "BWV0573 case" vs `flat_guitar`
- PLAN.md:363, :370-371 ("builds a package from the BWV0573 case") vs :363/DECISIONS.md:463 (`flat_guitar` oracle XML + stub WEM).
- Fix: add the files to Outputs; use `flat_guitar` in action 2.

## CR-437 [minor] PROTOCOL/PLAN S-002 counts are stale and ambiguous about which file is "the last pass"
- PROTOCOL.md:17 ("cold read passes 1–2; mechanical passes 1–2"); PLAN.md:76 (pre-mortem runs listed as round-2 = run 1, round-4 = run 2; `premortem/round-6-independent.md` exists); PLAN.md:80, :81 (output `plan/COLD_READ.md`, "last COLD_READ pass = 0 items") while passes live in `COLD_READ_PASS3.md`, `COLD_READ_PASS4.md`.
- Why it matters: the S-002 "max 5 passes" counter and the "last pass" file cannot be determined.
- Fix: list every run file and its number; say the highest-numbered `COLD_READ_PASSn.md` is authoritative.

## CR-438 [minor] Precedence of D-023 is not stated where readers start
- HANDOFF.md:14 (reading order item 3 "plan/DECISIONS.md — interfaces, algorithms, decision rules"); DECISIONS.md:1 header "(v3.2, S-002 amendments)"; many stale sentences remain (D-005 frequency range, D-006 x/8, D-010 "0.5 s" fades, D-011 synopsis without `--events-json`).
- Why it matters: only the last section says "this section wins"; a reader who implements from D-005/D-006/D-010 first will trip, and PLAN.md steps cite D-023 only through header notes.
- Fix: put the precedence sentence in HANDOFF, PROTOCOL and the DECISIONS title; add `--events-json` to the D-011 synopsis.

## CR-439 [minor] `provenance.collect()` in SPEC vs `collect(cli_args: dict)`; `hardware`/`cpu_count` overlap
- tests/SPEC.md:81 vs DECISIONS.md:434; DECISIONS.md:333, SCHEMAS.md:66-67 (`hardware` "platform.machine(), CPU count" and a separate `cpu_count`).
- Fix: say `collect(cli_args)`, and `hardware` = `platform.machine()` only.

## CR-440 [minor] NFR-6 evidence "run with no .NET on PATH in CI" is not a test
- plan/TRACEABILITY.md:57; tests/SPEC.md (no assertion); DECISIONS.md:462.
- Why it matters: S-033 requires status `met`; nothing produces the evidence (no CI step or test asserts `dotnet` is absent).
- Fix: add a CI step (`! command -v dotnet`) to S-004's `tests` job and name it as NFR-6 evidence.
