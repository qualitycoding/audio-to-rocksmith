# Cold read, pass 5 (independent run 5, plan v3.4, branch review/plan-v3)

Reader stance: an implementing engineer who has only this repo. Read in the order given in the brief (PROTOCOL, PLAN, DECISIONS, SPEC, SCHEMAS, HANDOFF, GATES, TRACEABILITY) plus ENVIRONMENT, GATE_LOG and `.checkpoints/state.json` for cross-checks. Precedence applied: D-024 > D-023 > earlier text. Items already fixed in passes 1-4 are not repeated. One item (CR-519) is a pass-4 item (CR-440) that the v3.4 amendments did not actually fix; it is re-listed once and says so.

Counts checked and found consistent (no item): 54 base / 57 lettered tests and the 17/9/15/12/4 split; 25 steps; every T-ID appears in TRACEABILITY; the eight oracle cases; ArrangementInput field order; `oracle.mode` values; module map for D-002 types.

Format: `CR-nnn [severity] title` · location · quote · why it cannot be resolved from the repo · competing readings · suggested fix.

---

## CR-501 [major] `chords.group` must cap a cluster at "the number of strings" but has no string-count input
- DECISIONS.md:237 "a chain is capped at `strum_max` total spread and at the number of strings (overflow starts a new cluster)"; DECISIONS.md:97 `a2rs.chords.group(events, window=0.030, strum_max=0.080)`.
- Why: the function receives neither the instrument nor the tuning, so 4 (bass) vs 6 (guitar) cannot be known. T-019 has no case that pins it.
- Readings: (a) hard-code 6 (bass clusters then may exceed 4 notes and fretmap drops the highest, T-014); (b) add a parameter (public-interface change after the freeze, so a halt).
- Fix: change the signature now to `group(events, window=0.030, strum_max=0.080, max_notes=6)` (pipeline passes `len(tuning)`), or delete the "number of strings" clause and say fretmap handles overflow.

## CR-502 [major] D-007 lets S-012 disable bass octave suppression on a T-023 result that cannot exist at S-012, and disabling would fail frozen T-030
- DECISIONS.md:182-184 "S-012 first re-runs the S3 spike ... if suppression does not raise bass T-023 F1, the rule is disabled and logged in DEVIATIONS.md"; PLAN.md:172-177 (S-012 Actions, Done-when "green", On failure "T-030 cannot pass with the D-007 rule → propose an alternative in BLOCKED.md"); SPEC.md:30 T-030 requires the suppression behaviour.
- Why: (1) T-023 needs the whole pipeline (S-018), so the stated decision criterion is not evaluable in S-012. (2) A disabled rule makes frozen T-030 red, which the Test Challenge Rule forbids editing; the two instructions point to different outcomes (log a deviation vs BLOCKED).
- Fix: make the criterion the S3-spike measurement (bass F1 with vs without the rule on the spike audio), state that a negative result goes to BLOCKED.md (T-030 is frozen), and delete the DEVIATIONS.md route; or move the decision to S-018.

## CR-503 [major] Three different dropped-note warning thresholds (1 % and 5 %), and it is unclear which layer applies which
- DECISIONS.md:188 "It is a **warning above 1 %**; `RangeError` only above 10 %, or above 1 % with `--strict`"; DECISIONS.md:325 "dropped-note fraction ... warn above 0.01"; DECISIONS.md:470 (D-024 1) "warning when `dropped*100 > 5*n`"; SPEC.md:32 "6 dropped (3 %) → ok without `--strict`"; D-023 item 15 (DECISIONS.md:449) "the pipeline recomputes the combined fraction ... and applies D-007's thresholds".
- Why: D-024 1 wins over D-007 for `clean.run`, but D-007/D-013 are still the text the pipeline is told to apply to the combined fraction (D-023 15), and D-007/D-013 were not edited to 5 %. At 3 % `clean.run` must emit no warning (D-024 1) while `report.json`'s pipeline check warns at > 1 % (D-013). Whether `CleanResult.warnings` is empty at 3 % is what T-032 asserts.
- Fix: one table: `clean.run` warns > 5 %; pipeline combined fraction warns > 5 % (or state both explicitly); edit D-007:188 and D-013:325 to match.

## CR-504 [major] Phrase-iteration length is stated three ways, and the "≥ 4 iterations for any song of ≥ 4 bars" guarantee is arithmetically false
- DECISIONS.md:218-219 (D-009) "one per `iter = max(8 bars, ceil(total_bars / 90))`"; DECISIONS.md:492 (D-024 22) "Iteration length = `min(8 bars, ceil(total_bars / 4))` further capped for long songs by `ceil(total_bars / 90)` ... so any song of ≥ 4 bars yields ≥ 4 iterations".
- Why: (1) "capped" for the /90 term is really a lower bound (`max`), but reads as `min`; D-009 is not marked superseded. (2) With `ceil`, N = 5 gives length 2 and ceil(5/2) = 3 iterations; N = 6 gives 3; N = 9 gives length 3 and 3 iterations. Package oracles need ≥ 4 iterations (D-020). (3) `total_bars` is not defined (whole song, or from the downbeat at/before the first note).
- Fix: `L = max(ceil(N/90), min(8, floor(N/4)))`, with N = bars from the first iteration downbeat to END; then ≥ 4 iterations for N ≥ 4; edit D-009 to point to it.

## CR-505 [blocking] S-010 must treat T-023 as a hard grid constraint, but T-023 can only be evaluated with `a2rs/params.json`, and S-010 may not write it until the grid is done
- PLAN.md:225 "T-023 is a hard grid constraint"; DECISIONS.md:466 (D-023 31) "configs that drop it below threshold are excluded"; DECISIONS.md:476 (D-024 6); SPEC.md:40 (T-023 runs `a2rs build --review`, which reads params through `params.load`); DECISIONS.md:149-150 (S-010 is the only writer of `params.json`; any change after G-001 invalidates it); PLAN.md:272 (S-018: "do not change params.json").
- Why: no interface lets a candidate config be passed to the pipeline or to the T-023 scoring (no `--params`, no env override, no `benchmark.py` hook for the synthetic fixture). Evaluating 27 configs through the frozen test would require editing `params.json` 27 times (forbidden outside S-010's writer role, and the test is frozen), or inventing a public CLI/API addition (halt rule). The implementer cannot tell which.
- Fix: say in D-005/S-010 that `scripts/benchmark.py` has a `--synthetic` mode that renders the T-023 fixture (via `make_fixtures.py`), runs `transcribe`+`clean` re-thresholding with the candidate config on the cached `model_output`, and scores with the same `match_notes` settings; the frozen pytest T-023 is then only the post-write check. Or allow an `A2RS_PARAMS` env override (and add it to D-002 now).

## CR-506 [major] T-050 is a done-when of S-023 but is an exit-code test that needs the `wem` stage of the pipeline (S-025)
- SPEC.md:70 "Missing Wwise ... → exit 11 with a message ...; fake console failing → exit 12"; PLAN.md:350-356 (S-023 Actions 2, Done-when "T-050 and T-076 green with the fake console"); S-023 depends only on S-022; the pipeline's `wem` stage is built in S-025 (PLAN.md:385).
- Why: exit codes come from `cli.main` mapping errors raised through the pipeline. At S-023 the pipeline has no `wem` stage, so a CLI-level T-050 stays red until S-025, contradicting the done-when. A library-level test (`wwise.convert` raises `WwiseNotFound`/`WwiseFailed` with `.exit_code`) would pass but is not what the row says.
- Fix: state that T-050 calls `a2rs.wwise.convert` and checks the exception class, `exit_code` and message, plus one `cli.main` call with a stubbed pipeline; or move T-050 to S-025's evidence and remove it from S-023's done-when.

## CR-507 [major] ID drawing, reuse and `package.build` ownership are split between S-019, S-022 and the pipeline, and T-075 cannot be green at S-022
- DECISIONS.md:104 "`None` ids are drawn/reused per D-010a" (`package.build(project, out_dir, ids)` has no work-dir argument); DECISIONS.md:474 (D-024 4) "the pipeline draws or reuses them via `ids.json`"; PLAN.md:282 (S-019 owns `work/<slug>/ids.json` reuse); PLAN.md:334 (S-022 Action 4 "DLC key/ID policy and `ids.json` reuse (D-010a, T-075)", Evidence T-075); SPEC.md:63 (T-075: same key rebuilt in the same work dir reuses IDs, `--new-ids` draws fresh, different stems give different WEM file IDs).
- Why: reuse needs a work directory and the CLI flag `--new-ids`; at S-022 only `package.build` exists, and the pipeline's `package` stage arrives in S-025. Three places claim the same behaviour with different inputs. Also `persistent_id`/`master_id` are part of `ids.json` but live in `ArrangementInput`, so `ids=None` cannot supply them.
- Fix: one owner: a function `a2rs.package.ids.load_or_draw(work_dir, dlc_key, new_ids) -> tuple[BnkIds, str, int]` (module and signature in D-002), used by the pipeline; `package.build(ids=None)` = draw fresh (no reuse). Split T-075 into the part verifiable at S-022 (function-level) and the CLI part at S-025.

## CR-508 [major] No module or function name for `sanitise` or the DLC-key derivation, so frozen tests T-053a/T-075 cannot be written against stubs
- DECISIONS.md:456 "`sanitise(s)` strips path separators ..."; DECISIONS.md:258 (DLC key formula); SPEC.md:73 (T-053a), SPEC.md:63 (T-075 non-ASCII key case); D-024 2b module map and S-003 stub list contain neither.
- Why: T-053a is an S-011 test, before any pipeline run exists, so it must call a function. The plan does not say whether it is `a2rs.cli.sanitise`, `a2rs.meta.sanitise`, etc., or what signature the key function has (inputs: artist, title, audio SHA-256, override). S-003 would invent a public interface and S-011 must match it.
- Fix: add to D-002: `a2rs.meta.sanitise(s: str) -> str`, `a2rs.meta.dlc_key(artist: str, title: str, audio_sha256: str, override: str | None = None) -> str` (raises `InputError`), and add `meta.py` to the S-003 stubs and S-011 Outputs.

## CR-509 [major] Time base of `notes.json` (`events`, `fretted`) is not stated, and T-023 scores it against pre-lead-in reference times
- SCHEMAS.md:9 notes.json shape; SCHEMAS.md:28 (`events_raw.json` is "before lead-in"); SPEC.md:40 (T-023 scores `notes.json` `fretted` against the rendered note set); DECISIONS.md:499 (`notes.mid` is post-lead-in).
- Why: in the default Wwise mode `apply_lead_in` shifts events by P. If `fretted` is post-shift, T-023 only passes when P = 0 or the test re-subtracts `report.json lead_in.pad_s`; if pre-shift, `fretted` and `arrangement.xml` use different time bases and T-024/T-071 comparisons differ. Both are plausible.
- Fix: state "notes.json times are in original-audio seconds (before lead-in); `arrangement.xml`, `notes.mid` are after lead-in", or add `lead_in_s` to notes.json and say T-023 subtracts it.

## CR-510 [major] `--resume-from xml` after a user edit has no source for the audio pad P (or the shifted grid)
- DECISIONS.md:329 "`--resume-from xml` reads `work/<slug>/arrangement.xml` ... and continues from SNG conversion"; PLAN.md:385 (S-025: "lead-in padding of the audio (`audio_padded.wav`)"); SCHEMAS.md:29 `state.json` = `{schema_version, stage, audio_sha256, params_sha256, stages_done, utc}`; SCHEMAS.md:11 `report.json.lead_in.pad_s`.
- Why: when stages `beats`/`lead_in` are skipped, the `wem` stage still has to pad the audio by the same P that the XML was shifted by. Neither state.json nor the resume text says to read `report.json`, and a user-edited XML may have a different `songLength`. Readings: read `report.json` (unspecified), re-derive from XML `ebeats` (undefined), recompute the grid (changes the user's XML timing).
- Fix: say "P = `report.json lead_in.pad_s` (written by the first run; missing → `InputError`), and `songLength` in the edited XML must equal audio + P within 0.5 s (T-078 assertion)".

## CR-511 [major] What the pipeline does without `--review` before S-025 exists, and what T-024 compares after `--resume-from xml`
- PLAN.md:267, 282, 385; SPEC.md:41 "`--resume-from xml` on the unedited XML yields an identical `FretNote` list (read back with `tests/helpers.arrangement.read_fretnotes`...) to the uninterrupted run"; SPEC.md:71 (T-051 reruns after a fault at `transcribe:done`, compares `notes.json` and `arrangement.xml`); PLAN.md:282 "stages up to arrangement.xml; the post-XML stages are added by S-025".
- Why: (1) At S-018/S-019 a run without `--review` has no defined behaviour after `arrangement.xml` (stop silently, raise `NotImplementedError`, or exit 0?). (2) A resumed-from-xml run produces no new artefact before S-025 (it reads `arrangement.xml` and has nothing to write), so "identical `FretNote` list to the uninterrupted run" compares the file with itself. (3) Whether T-024/T-051 pass `--review` is not stated.
- Fix: define "before S-025, a run without `--review` stops after `validate` and exits 0 with a warning", and state that `--resume-from xml` re-emits `arrangement.xml` (and `notes.mid`) from the parsed XML so T-024 has an output; and say T-051 uses `--review`.

## CR-512 [major] `a2rs verify` check IDs and the source of the expected entry list are not defined
- DECISIONS.md:53-54, 106 (`Check(id, passed, detail)`, `VerifyReport`); SPEC.md:52 (T-061 compares against `tests/expected/psarc_entries_*.json`); SCHEMAS.md:24 (`e2e.json verify.checks[{id, passed, detail}]`); PLAN.md:369, 407 ("all verify reports pass").
- Why: it is unclear whether the product `verify.run` performs the T-061 entry comparison (the expected files are under `tests/`, not in the wheel and not available to an end user), and what `Check.id` values are ("T-060" strings? names?). T-077 and T-063 also need project knowledge (the DLC key, the XML). S-030's done-when and the e2e schema depend on these IDs.
- Fix: list the checks `verify.run` performs with fixed ids (e.g. `toc`, `entries`, `sng_counts`, `lengths`, `note_times`, `banks`) and say which of T-061's assertions live in the test (using the expected JSON) and which in `verify`.

## CR-513 [minor] `validate.check` default `max_fret` still 24 in the interface table
- DECISIONS.md:100 `max_fret: int = 24`; DECISIONS.md:497 (D-024 27) says 22. D-024 wins; the table is a stale sentence a reader copying D-002 would follow. Fix: edit line 100.

## CR-514 [minor] D-010 still says the preview fades are 0.5 s
- DECISIONS.md:251 "28 s excerpt ... 0.5 s fade in/out"; DECISIONS.md:103 and :459 (D-023 25) say 2.5 s in / 3.0 s out. Fix: edit D-010.

## CR-515 [minor] Defaults for `Meta.version`, the three `*_sort` fields, and the sources of `volume_preview` / `volume_main` in `--audio-wem` mode are unspecified
- DECISIONS.md:71-73, 440 (D-023 7 gives defaults only for `builder_version`, `author`, `app_id`); DECISIONS.md:66-67, 372-374 (volume from "the WAV"); PLAN.md:392; S-030/T-025 use `--audio-wem`.
- Why: the oracle `project.json` is written in S-005 before a2rs's defaults exist, so "exactly the a2rs default values" has no definition for `version` and sort values; with `--audio-wem` the preview WAV does not exist, so `volume_preview` has no source. Fix: `version = "1"`, `*_sort = the plain value`, `volume_preview` = `volume_main` when no preview WAV (or computed from the stem excerpt).

## CR-516 [minor] SCHEMAS gaps: `e2e.json` has no field for the recorded flags; `perf.json` has no schema; "All JSON ... `schema_version: 1`" contradicts lists and `ids.json`; `final_runs.log` column order
- SCHEMAS.md:3 vs SCHEMAS.md:24 (list-valued `e2e.json`, `env.json`) and :26 (`ids.json` without `schema_version`); DECISIONS.md:464 (D-023 29) and PLAN.md:401 "record the choice in `results/e2e.json`" vs the row shape; PLAN.md:434 `results/perf.json`; SCHEMAS.md:30 vs :34 (rows "add `datasets_sha256`" but the log line lacks it and its position is not given).
- Fix: add `flags:[str]` to e2e rows, a `perf.json` shape (`{case, seconds, peak_rss_mb, machine}`), say which files are exempt from `schema_version`, and give the final log's column order.

## CR-517 [minor] Outputs lists and step order omissions that leave file ownership ambiguous
- PLAN.md:141 (S-003 Outputs omit `tools/crosscheck/check.js`, `scripts/benchmark.py`, `scripts/wwise_selftest.py`, `tests/conftest.py`, `tests/helpers/`); PLAN.md:140 (Action 4 hashes the files, "then" adds the FROZEN header: the header must precede hashing; and `check.js` is not in the hash list although D-024 8 says it is); PLAN.md:235 (S-010 Outputs omit `results/final_runs.log` and `.github/workflows/results.yml`); PLAN.md:283-286 (S-019 writes `io.atomic_write` but Outputs omit `a2rs/io.py`; S-018 writes files with no atomic helper yet); PLAN.md:158 (S-011 Outputs lists `errors.py`, fully implemented in S-003); nothing says who registers the markers `datasets`, `wwise_host`, `linux_tf` (pytest warns, or errors under `--strict-markers`).
- Fix: correct the lists, say "add the header, then hash", register markers in `pyproject.toml` in S-004, and allow S-018 to write via plain `open` until S-019.

## CR-518 [minor] CI install set and helper scripts are under-specified
- PLAN.md:87, 98 (`tests` job "installs its lock"); SPEC.md:40 (T-023 needs `mir_eval`, which is only in `requirements-bench.lock`); PLAN.md:94 (`requirements-dev.lock` is one file for three OS runners; compile target/`--universal` not given); PLAN.md:100-101 (`scripts/ci_local.sh` has no definition); DECISIONS.md:457 (D-023 23: `_build_info.json` "written by S-004's packaging config": no mechanism); PLAN.md:352 (fake console is "a script", which does not run as a `WwiseConsole` on a Windows runner); S-004 creates the `tests` job before any tests exist (empty `pytest` exits 5).
- Fix: say the tests job installs runtime + dev + bench locks; compile dev with `--universal`; define `ci_local.sh` as the CI steps in order; specify the `_build_info.json` writer (a `scripts/write_build_info.py` called in CI and before `uv build`); make the fake console a Python file invoked via a `.cmd`/shell shim; guard the job with `if: hashFiles('tests/**')`.

## CR-519 [minor] (carried over from CR-440, not fixed) NFR-6 evidence is not a test
- TRACEABILITY.md:16 "T-065, T-067 run with no .NET on PATH in CI"; S-004's `tests` job (PLAN.md:87) has no such step. Fix: add `! command -v dotnet` (or the `where` equivalent) to the `tests` job and name it as NFR-6 evidence.

## CR-520 [minor] Garbled and self-contradicting sentences
- DECISIONS.md:345-346 "truncated to 3 decimals, not rounded / into `a2rs/sng/`. Vocals conversion ..." (a clause of the "port ... into `a2rs/sng/`" sentence was spliced in); PLAN.md:348 "`the four `wwise20*.zip` fixtures (per `PATHS.md`)` templates (MIT; copied in S-005)"; DECISIONS.md:301-302 "needs ≥ 120 GB free disk or a streaming extractor ... requires ~15 GB free disk after extraction" (which applies to a streaming host?). Fix: reword; state 15 GB for streaming, 120 GB otherwise.

## CR-521 [minor] "Binaries are never committed" vs committed vendored binaries
- PROTOCOL.md:32 "Binaries are never committed, except the fixtures listed in the manifests"; PLAN.md:332, 350 (`a2rs/_vendor/res/rsenumerable_*.flat`, `a2rs/_vendor/wwise_templates/*.zip` are copies, and a2rs-written `.dds` assets). They are not in either manifest (the manifests list the `tests/` copies). Fix: add "vendored runtime assets listed in `a2rs/_vendor/VENDORED.md` and THIRD_PARTY.md" to the exception.

## CR-522 [minor] Auto-resume hash covers neither metadata nor `--events-json`, so edits can reuse stale stage outputs
- DECISIONS.md:488 (D-024 18) `params_sha256` list: no artist/title/album/year/art/dlc_key/preview_start, no events-json hash; `arrangement.xml` embeds metadata (D-009).
- Readings: reuse the old XML (stale artist), or re-run. Fix: add the metadata fields to the hash, or say metadata is applied again after `arrangement` by patching the XML (and name the fields), and include the SHA-256 of `--events-json` in `state.json`.

## CR-523 [minor] S-005 fixture list and BWV0573 facts are incomplete against later requirements
- PLAN.md:115 "`instrumental.{xml,sng}` ... the unpacked SNG" (several upstream files of that name; only the `.xml` is disambiguated by D-023 5); PLAN.md:122 records WEM durations and wav first-sound time but not the wav duration, which D-024 23 (DECISIONS.md:493) requires to equal the WEM ±0.01 s.
- Fix: name the `.sng` paths (by md5 as done for `instrumental.xml`) and add "wav duration" to Action 6.

## CR-524 [minor] The `verify` pipeline stage and exit 14 are not part of S-025
- DECISIONS.md:447 stage list ends `..., package, verify`; PLAN.md:385 (S-025 actions end at `package.build`/atomic write; "exit codes 10–13"); DECISIONS.md:278 exit 14. Whether `a2rs build` runs `verify` after packaging, and what a failure does (exit 14, delete the psarc?) is unspecified. Fix: say `verify` is run automatically, failure → exit 14, package kept and flagged.

## CR-525 [minor] `RunArgs` field types, `--events-json` in the CLI synopsis, and whether `clean` runs on `--events-json` events
- DECISIONS.md:447 "frozen dataclass mirroring D-011 (field names = flag names with `_`)"; D-011 synopsis (DECISIONS.md:268-272) lacks `--events-json`; DECISIONS.md:446 ("skips transcription"; `events_raw.json` is the pre-clean output of `transcribe`).
- Why: types of `tuning` (name or list), `time_signature` (str or tuple), `stem`, and defaults are not given; the stub in S-003 must fix them. It is also unstated whether `clean` still runs on supplied events (it does if they are "raw"; T-025's synthetic events then go through merge/min-duration). Fix: list `RunArgs` fields with types, add `--events-json` to the synopsis, and state that `clean` runs.

## CR-526 [minor] `tests/helpers/project_loader.py` mapping from the upstream project JSON to `Project`
- DECISIONS.md:385-386, 439 (project.json uses upstream PascalCase keys `Version, DLCKey, ArtistName, ...`; `Project`/`Meta`/`ArrangementInput` use different names, `volume_*` have no listed source key, paths such as `BWV0573.wem` are bare). The key mapping and the base directory for relative paths (via `PATHS.md` names?) are not specified. Fix: add a mapping table or say "`project.json` is written in a2rs field names, not upstream's; the harness converts".

---

**Total items: 26 (CR-501 .. CR-526).**
Severity tally: blocking 1 (CR-505); major 11 (CR-501, 502, 503, 504, 506, 507, 508, 509, 510, 511, 512); minor 14 (CR-513 .. CR-526).

Consequence under the plan's own rules: this is run 5 of at most 5; non-zero items mean S-002's done-when ("highest-numbered `COLD_READ*.md` = 0 items") is not met and PLAN.md:83 applies (BLOCKED with options; a further run needs the human).
