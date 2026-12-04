# Cold read, pass 6 (independent run 6, plan v3.5, branch review/plan-v3)

Reader stance: an implementing engineer who has only this repo. Read: PROTOCOL, PLAN, DECISIONS, SPEC, SCHEMAS, HANDOFF, GATES, TRACEABILITY, plus BLOCKED.md, DEVIATIONS.md, ENVIRONMENT.md, ASSUMPTIONS.md, `.checkpoints/state.json`, and the pass 3-5 reports (to avoid repeats). Precedence applied: D-025 > D-024 > D-023 > earlier text. Items fixed in passes 1-5 are not repeated.

Counts checked and found consistent (no item): 54 base / 57 lettered tests and the 17/9/15/12/4 split (re-counted by script); every base T-ID appears in TRACEABILITY (script); 25 steps; ArrangementInput field order; D-007/D-024 1 integer thresholds against the five T-032 cases (1, 6, 12, 25 of n = 200 all give the stated outcome); phrase-iteration formula (D-025 6) gives >= 4 iterations for N >= 4 and <= 90 for large N; the T-027(a) arithmetic (P = 2.0 s) holds.

Format: `CR-nnn [severity] title` · location · quote · why it cannot be resolved from the repo · competing readings · suggested fix.

---

## CR-601 [major] Spike S14 (T-023 thresholds) has no procedure, and at S-003 there is no pipeline to measure
- DECISIONS.md:521 (D-025 3) "Before the freeze S-003 runs spike S14 on the exact `make_fixtures.py` note sets (guitar and bass, seed 0) and writes `t023_thresholds.json` = {guitar: min(0.90, floor(F1_measured − 0.03, 0.01)), ...}"; PLAN.md:131, 141; SPEC.md:40 (T-023 scores `notes.json` `fretted` after `a2rs build --review`), SPEC.md:98.
- Why: at S-003 every `a2rs` stage is a `NotImplementedError` stub (PLAN.md:137), so "F1_measured" cannot be the pipeline's F1 that T-023 later tests. Nothing says what S14 runs: raw `basic_pitch.inference.predict` + `match_notes`, or a throwaway prototype of merge/min-duration/octave/range/fretmap. The two give different F1, and T-023 is frozen and cannot be re-thresholded if the real pipeline scores lower (the "−0.03" margin is the only slack).
- Readings: (a) S14 = predict on the rendered audio with D-005 defaults, scored on (onset, midi) only (an upper bound for the pipeline); (b) S14 = prototype of the full chain in the spike directory.
- Fix: state the S14 procedure and scored stage; if (a), say the threshold is an upper bound and add the margin that covers clean/fretmap loss; or move writing `t023_thresholds.json` to S-018 as the first act before T-023 is run, outside the freeze (and say how the frozen hash treats it).

## CR-602 [major] S-025 does not depend on S-024, but its evidence and D-025 15 need `a2rs verify`
- PLAN.md:383 "Depends on: S-019, S-022, S-023"; PLAN.md:385 (Actions end at "exit codes 10–13"); PLAN.md:387 "Evidence produced: T-025, T-078"; SPEC.md:42 (T-025 "writes a `_p.psarc` that passes `a2rs verify`"); DECISIONS.md:533 (D-025 15) "`a2rs build` runs `verify` after packaging; failure → exit 14"; DECISIONS.md:461 stage list ends `package, verify`; `verify.py` is an S-024 Output (PLAN.md:371).
- Why: formally S-025 can start (and finish) before `a2rs/verify.py` exists; T-025 cannot go green without it, and nobody owns adding the `verify` stage and exit 14 to the pipeline (S-025 Actions omit it; S-024 Outputs list only `verify.py` and workflows). The glance list orders S-024 before S-025, but the step headers do not say so.
- Readings: (a) S-025 owns the `verify` stage and waits for S-024; (b) S-024 adds the stage to `pipeline.py` (not in its Outputs).
- Fix: S-025 Depends on add S-024; Actions add "run `verify` after packaging, exit 14, flag in report.json"; Outputs/Evidence add exit 14.

## CR-603 [major] T-075 is one frozen ID with two parts, but S-022's done-when is "all green" and S-025's evidence omits it
- PLAN.md:337 "Evidence produced: T-066, T-069, T-073, T-074, T-075"; PLAN.md:338 "Done when: all green"; PLAN.md:387 (S-025 Evidence: T-025, T-078); DECISIONS.md:531 (D-025 13) "T-075 is split: function-level (`load_or_draw`, S-022) and CLI-level (`--new-ids`, S-025)"; SPEC.md:98.
- Why: if T-075 is one test function, S-022 cannot finish (the CLI half needs the S-025 pipeline). If it is two functions, they have no IDs the done-when can name, and S-025 never lists the second.
- Fix: say how the frozen test is split (e.g. `T-075a` function-level, `T-075b` CLI-level, counted as variants; update the 54/57 counts and TRACEABILITY) or word S-022's done-when as "the function-level part of T-075" and add the CLI part to S-025's evidence.

## CR-604 [major] T-077's `Play_<DLCKey>` hash form is "confirmed in S-022", but T-077 is written and frozen in S-003
- SPEC.md:65 "the HIRC event ID equals the hash of `Play_<DLCKey>` that the ported `SoundBank.fs`/`AttributesCreation.fs` computes (S-022 confirms the exact form from the F# source)"; PLAN.md:337 "the S-022 author confirms the exact `Play_<DLCKey>` hash form"; PLAN.md:140 (freeze at S-003).
- Why: the frozen test must contain (or call) the hash function. After the freeze S-022 cannot change it (Test Challenge Rule), and S-003 has no instruction to read the F# source for it. Readings: (a) S-003 reads `SoundBank.fs`/`AttributesCreation.fs` in `refs/` and encodes the hash in the test (S-022's "confirm" is a no-op); (b) the test imports the port's own hash function (then it checks the port against itself, and S-003 cannot import it as it is a stub).
- Fix: put the hash form into D-010a/S-003 explicitly (e.g. test uses an independent re-implementation in `tests/helpers/`, written by S-003 from the F# source and cross-checked against the oracle BNK's event ID for `flat_guitar`), and delete "S-022 confirms".

## CR-605 [major] T-068's "byte-identical to `a2rs verify`'s" SNG has no interface
- SPEC.md:59 "psarcjs opens an `a2rs`-written package produced by the Python job (uploaded as an artifact), lists the same entries, and extracts a decrypted SNG byte-identical to `a2rs verify`'s"; PLAN.md:370; DECISIONS.md:113 (`verify.run -> VerifyReport`), :492 (D-024 8: `check.js` frozen in S-003).
- Why: `VerifyReport`/`Check` carry no SNG bytes, `a2rs verify` has no dump option, and no file name, directory, argv or exit-code contract is given between the Python job, the artifact and `check.js`. S-003 must write `check.js` (frozen) before S-024 defines any of that; S-024 may not edit it.
- Fix: specify in SPEC/D-024: Python job writes `crosscheck/<case>.psarc` and `crosscheck/<case>.sng.expected` (produced by the vendored reader, not by `verify`), `node check.js <psarc> <expected.sng>` exits 0/1, and name the entries listed.

## CR-606 [major] No function produces the per-song tone (with `Key`), yet T-029 and `ArrangementInput.tone` need it
- DECISIONS.md:468 (D-023 20) "`default_tone_{guitar,bass}.json` = the full tone object ... except `Key`"; DECISIONS.md:497 (D-024 13) "T-029: ... `Key == "<dlc_key lower>_<guitar|bass>"`"; DECISIONS.md:454 (a2rs writes `Key`); D-002 (DECISIONS.md:64-65) `ArrangementInput.tone: Path`; SPEC.md:45; PLAN.md:253 (S-017 copies the JSONs).
- Why: the table of public functions (D-002) has no tone loader/writer. T-029 (frozen, S-003, red at S-017) must call something to get a tone whose `Key` depends on the DLC key, and the pipeline must write a tone file for `ArrangementInput.tone`. Which module, name and signature is invented by S-003 (a public-interface addition after D-002).
- Fix: add to D-002, e.g. `a2rs.arrangement.default_tone(instrument: str, dlc_key: str) -> dict` and `write_tone(path, tone)`, and state T-029 calls it; list the file in S-017 Outputs.

## CR-607 [major] NFR-6 evidence ("first step fails if `dotnet` is on `PATH`") is likely unsatisfiable on the hosted runners it names
- DECISIONS.md:530 (D-025 12) "the `tests` job ... its first step fails if `dotnet` is on `PATH` (NFR-6 evidence)"; TRACEABILITY.md:16; PLAN.md:98 (jobs on `ubuntu-latest`, `windows-latest`, `macos-latest`).
- Why: to my knowledge GitHub's hosted images ship a .NET SDK on PATH (the repo contains no evidence either way; S-004's done-when is a green CI). If so the tests job is red on every OS from S-004 on, and the implementer must invent a different test of "no .NET at runtime". Readings: (a) keep the PATH check and remove/shadow dotnet first (`PATH` filtering, `DOTNET_ROOT` unset); (b) assert instead that nothing under `a2rs/`, the wheel and the locks references dotnet.
- Fix: say how: "remove dotnet directories from PATH in the job's first step, then assert `dotnet --version` fails", or restate NFR-6 evidence as a source/lock grep.

## CR-608 [major] S-005 does not produce the S13 records that D-025 8 and 10 assign to it, and the S13 directory has two names
- PLAN.md:122 (S-005 action 6: `research/spikes/S13-bwv0573/README.md`: WEM durations, first-sound time; wav duration per D-025 20), PLAN.md:123 (Outputs list only `S13-bwv0573/`); DECISIONS.md:526 (D-025 8) "S-005 commits `research/spikes/S13-fixtures/fixture_facts.py` and its output"; DECISIONS.md:528 (D-025 10) "S-005's S13 spike records the pyloudnorm L for the wav, ogg and flac variants".
- Why: an implementer following the step (Actions, Outputs, Done-when) produces neither `fixture_facts.py` (needed by T-026, frozen at S-003) nor the pyloudnorm L values (needed by T-069), and sees `S13-bwv0573` vs `S13-fixtures`. SPEC.md:98 refers to "the per-fixture record of S13" without a path.
- Fix: add both to S-005 Actions/Outputs/Done-when, pick one directory (or two named spikes) and use the same path in SPEC T-026/T-069.

## CR-609 [minor] Stale sentences still present in D-007 and D-024 that contradict D-025 (precedence resolves them, but readers of the cited section follow the old text)
- DECISIONS.md:195-197 (D-007) "if suppression does not raise bass T-023 F1, the rule is disabled and logged in DEVIATIONS.md" vs :521 (D-025 3) "`clean.run` always applies the suppression rule ... S-012 writes BLOCKED.md (there is no DEVIATIONS route)" and PLAN.md:176-178 (`Relevant decisions: D-007`). DECISIONS.md:485 (D-024 2) "T-024 and T-051 legitimately use `--resume-from xml`" vs :520 (D-025 2, T-051 is plain auto-resume). DECISIONS.md:494 (D-024 10) "thresholds 0.90 guitar / 0.85 bass were measured" vs D-025 3 (file-derived). DECISIONS.md:516 (D-024 32) precedence line omits D-025.
- Why: D-024 says "the stale sentences it replaces were also edited in place" (DECISIONS.md:483); these were not. D-007's criterion also cannot be evaluated at S-012 (T-023 needs S-018), which is the point of D-025 3.
- Fix: edit those sentences in place (or add "see D-025 n" markers).

## CR-610 [minor] Status and counting text still describes run 5 / v3.4 and a cap of 5
- HANDOFF.md:3 "PLAN v3.4 ... awaiting independent re-review (S-002 run 5, the last allowed). Precedence: D-024 > D-023 > earlier"; PLAN.md:3 "**S-002 is BLOCKED pending a human decision**" (BLOCKED.md is RESOLVED, DEV-011; state.json says run 6); PLAN.md:76, 78 "(max 5 runs in total)", "(max 5 passes)"; PROTOCOL.md:17 lists run files only up to run 5, and names no file for the run-6 pre-mortem (`round-12-independent.md`?).
- Why: HANDOFF is the first file read and omits D-025 from the precedence line; the run-6 report names are not given, so "the highest-numbered file" rule has no stated successor for the pre-mortem.
- Fix: update HANDOFF/PLAN headers (v3.5, D-025 first, run 6 under DEV-011, cap 6) and name the run-6 files (`premortem/round-12-independent.md`, `COLD_READ_PASS6.md`, `MECHANICAL_CHECK_PASS6.md`).

## CR-611 [minor] SCHEMAS.md was not updated for D-025 17 and still differs from D-012 on the `final_runs.log` columns
- SCHEMAS.md:3 "All JSON ... `schema_version: 1`" (D-025 17 exempts `e2e.json`, `env.json`, `ids.json`); SCHEMAS.md:24 (`e2e.json` row without `flags`); no `results/perf.json` entry; SCHEMAS.md:30 "`n<TAB>utc<TAB>benchmark_commit<TAB>params_sha256<TAB>instrument<TAB>f1_micro`" and :34 "final_runs rows add `datasets_sha256`" vs DECISIONS.md:535 (D-025 17) "`n, utc, benchmark_commit, params_sha256, datasets_sha256, instrument, f1_micro`" vs DECISIONS.md:307 (D-012: "UTC time, commit, params SHA-256, dataset-hash file SHA-256, F1" with no `n` or instrument). Also D-012's "second look" label has no field in the `benchmark.json` schema (SCHEMAS.md:19-20), and "a second pre-registered row" (default-parameter F1, DECISIONS.md:307) is unclear next to `f1_default_params` in the same row.
- Why: SCHEMAS.md is "fixed before the freeze" and is the source for the frozen `tests/helpers/schemas.py` and `benchmark_checks.py`; the implementer must merge three texts.
- Fix: apply D-025 17 to SCHEMAS.md, make D-012's log description point to it, add a `run_label` field ("first"|"second look") or drop the label, and say default-parameter F1 is a field, not a row.

## CR-612 [minor] "Transcription cache disabled" (T-071) has no mechanism
- SPEC.md:79 "two runs with separate fresh work dirs and the transcription cache disabled"; DECISIONS.md:500 (D-024 16); D-002 (`transcribe.run(..., cache_dir)`, DECISIONS.md:100) and `RunArgs` (DECISIONS.md:534) have no cache flag or directory; the work layout puts `model_output.npz` in the work dir (DECISIONS.md:124).
- Readings: (a) cache = the work dir, so a fresh dir already means "disabled" and the phrase is redundant; (b) there is a separate cache dir (D-012 uses `work/bench/`) and a switch that does not exist.
- Fix: state what `pipeline.run` passes as `cache_dir` (the work dir) and delete "cache disabled", or add a flag/env var to D-011/RunArgs.

## CR-613 [minor] Generators for `appid`, `toolkit.version` and album art DDS are not named, yet T-074 compares them
- SPEC.md:62 "Manifest JSON + HSAN + aggregate graph + appid + toolkit.version for each oracle package case equal the oracle entries"; DECISIONS.md:112 (the only generator functions: `xblock`, `manifest`, `hsan`, `graph`, `showlights`, `bnk`); PLAN.md:331 (S-022 action 1 lists appid and toolkit.version, action 3 DDS).
- Why: T-074 (frozen S-003) must call something. Readings: (a) `package.build` and read the entries from the PSARC (then T-074 depends on everything and is not "function-level"); (b) additional `a2rs.package.*` functions with unspecified names.
- Fix: add the missing function signatures to D-002 (e.g. `appid.create() -> str`, `toolkit_version.create(project) -> str`) or say T-074 reads those two entries from a `package.build` output.

## CR-614 [minor] FROZEN header scope and the hash list in S-003
- SPEC.md:9 "first line `# FROZEN — see tests/FROZEN_MANIFEST.sha256 — do not edit`"; PLAN.md:140 "sha256sum all test files, small fixtures, oracle files, schema and expected files and the generators ... add the constant FROZEN header line **first**, then hash"; DECISIONS.md:492 (D-024 8: `tools/crosscheck/check.js` hashed).
- Why: a `#` first line is invalid in JSON, XSD, binary SNG/WEM/PSARC and `.sha256` files and would break them; the plan does not say the header applies to `.py`/`.js` only (JS uses `//`). `check.js` and `tests/conftest.py`/`tests/helpers/**` are not named in Action 4's hash list.
- Fix: "header on `tests/**/*.py` and `tools/crosscheck/check.js` (comment syntax per language); other files hashed as is" and list the files in Action 4.

## CR-615 [minor] CI install set and package importability are still under-specified
- PLAN.md:94-95 (bench lock "compiled with the runtime lock as a constraint (`-c`)" — which of the three OS locks?), :98, DECISIONS.md:530 (D-025 12: `tests` job installs "runtime, dev and bench locks"); ENVIRONMENT.md:21 (install command without `-e .`); PLAN.md:87 (`tests` job created in S-004, before any test exists).
- Why: (1) with `-c requirements-linux.lock` the bench lock (hashes, versions) may conflict with `requirements-win.lock`/`-mac.lock` when both are installed on those runners; (2) nothing installs `a2rs` itself or sets `pythonpath`, so `import a2rs` in tests depends on invocation (`python -m pytest` vs `pytest`); (3) `pytest` with no test files exits 5, so the `tests` job is red until S-003 (S-004's done-when names only the import job, so this is tolerated but unstated).
- Fix: compile the bench lock per OS (or `--universal`), add `[tool.pytest.ini_options] pythonpath = ["."]` or `uv pip install -e .` to ENVIRONMENT/S-004, and state the `tests` job is allowed to be red/skipped before S-003.

## CR-616 [minor] "GuitarSet tuning set" is not defined as a set
- PLAN.md:233 "Tune guitar on the GuitarSet tuning set"; DECISIONS.md:149, 159 "objective = micro-F1 on the GuitarSet tuning set (D-012)"; DECISIONS.md:298 "Guitar, tuning set: GuitarSet ... all players 00-05 minus the two mis-timed excerpts (358 excerpts)"; SCHEMAS.md:19 `set:"guitarset-tuning"`; SPEC.md:88 (T-042 splits 360 = 358 + 2).
- Why: D-012 reads as "tuning set = all 358 excerpts", which is also the upper-bound set; but the name suggests a subset and no split is given. Readings: (a) tune on all 358 (then the upper bound is tuned-on data, so say so); (b) a seeded subset (size/seed missing).
- Fix: one sentence in D-012: "the tuning set is all 358 processed excerpts" or give the subset rule.

## CR-617 [minor] The committed synthetic `events_raw.json` for T-025 has no content spec
- DECISIONS.md:354 (D-015) "a committed synthetic `events_raw.json` whose first note is at 4 s"; SPEC.md:42; D-023 4 (DECISIONS.md:450: committed under `tests/fixtures/generated/`).
- Why: S-003 must invent it; it must survive `clean`, `validate` (>= 4 iterations, last note before 42.48 s, in range for the default instrument/tuning), with the `--bpm 120 --first-beat 0` grid. Not stated: instrument for T-025, number of notes, pitch range, last note time, whether it is the same note set as T-023's.
- Fix: give a generator rule (e.g. 8 quarter-note notes per bar from 4.0 s to ~40 s, E-minor pentatonic, velocity 0.6, guitar) in `make_fixtures.py` terms.

## CR-618 [minor] Inclusive 30 ms boundary needs a float tolerance that no text gives
- DECISIONS.md:250 "gap ... ≤ `window` (30 ms; the boundary is inclusive)"; SPEC.md:28 "onsets 30 ms apart grouped (inclusive), 31 ms apart not".
- Why: onsets are floats in seconds; `0.130 − 0.100` is not exactly `0.030`. T-018 states ±1e-9 for beat intervals but T-019 states no epsilon; a frozen fixture such as (0.100, 0.130) fails an exact `<=` with some implementations.
- Fix: say "compare with a tolerance of 1e-9 s" in D-009b.

## CR-619 [minor] SPEC rows still differ from the decisions that override them
- SPEC.md:60 (T-069) "`compute(wav) == −0.2` for BWV0573 wav, ogg and flac variants" vs DECISIONS.md:528 (D-025 10: ogg within ±0.1 unless recorded as −0.2); SPEC.md:43 and DECISIONS.md:496-497 (T-026 "four upstream fixtures") vs DECISIONS.md:377 (D-018 names three, omitting `instrumental_capo.xml`); SPEC.md:98 only partly lists these.
- Why: PROTOCOL.md:27 says the decision wins and "the row is a defect to fix"; SPEC says "NOT FROZEN", so the rows should be fixed before S-003 copies them into tests.
- Fix: edit the two rows and D-018 in place.

## CR-620 [minor] `mido (or pretty_midi)` leaves the MIDI writer open, and the lock/pyproject depend on it
- DECISIONS.md:144 "mido (or pretty_midi)"; PLAN.md:93 (`pyproject.toml` "direct runtime deps per D-004"); ENVIRONMENT.md:7 (`requirements.lock` already pins `pretty-midi`); DECISIONS.md:513 (D-024 29: notes.mid content, program numbers, tempo map).
- Why: S-004 must choose before S-011..S-018 use it, and tempo-map writing differs (mido: tempo meta events; pretty_midi: `_tick_scales`). Reader cannot tell which satisfies the notes.mid spec. Fix: pick one (mido, since tempo maps are explicit) in D-004.

## CR-621 [minor] T-054 waiver format is not defined, but a CI job must parse it
- SPEC.md:76 "zero un-waived advisories of any severity (waivers in `SECURITY.md` ...)"; PLAN.md:363, 371 (S-024 creates `audit.yml`), PLAN.md:432 (S-032 creates `SECURITY.md`); DECISIONS.md:476 (D-023 27).
- Why: `audit.yml` is written in S-024, before `SECURITY.md` exists (S-032), and nothing says how the job maps a waiver in prose to `pip-audit --ignore-vuln ID` (machine-readable list, file name, line format). Until S-032 the job is red or the waiver list is empty.
- Fix: define `SECURITY.md` section "Waivers" as lines `WAIVER <ID> <severity> <reason>` parsed by `scripts/audit_waivers.py`, create an empty `SECURITY.md` in S-024.

---

**Total items: 21 (CR-601 .. CR-621).**
Severity tally: blocking 0; major 8 (CR-601 .. CR-608); minor 13 (CR-609 .. CR-621).

None of the majors is a contradiction that stops all work: each is a place where an implementer must invent an interface, a procedure or a dependency that a frozen test or a later step will then rely on (CR-601, 604, 605, 606 would be baked into frozen files at S-003). Under the plan's own rule (highest-numbered `COLD_READ*.md` must have 0 items) S-002's done-when is not met.
