# Cold read, pass 8 (plan v3.7; S-002 run 8)

Reader: fresh-context implementer with only this repo. Read: PROTOCOL, PLAN, DECISIONS (D-001..D-027), tests/SPEC.md, SCHEMAS, HANDOFF, GATES, TRACEABILITY, plus ENVIRONMENT, ASSUMPTIONS, DEVIATIONS, GATE_LOG, `.checkpoints/state.json`, S6/S11 spike READMEs.
Items fixed in passes 1-7 are not repeated. Counts, test IDs and the traceability tables were cross-checked and are consistent (54 base / 58 lettered; 17/9/16/12/4; every T-ID is in TRACEABILITY and has an owning step's Evidence line). Line numbers are from the files as they stand on `review/plan-v3`.

## CR-801 [major] The stated precedence omits D-027 in three places
- HANDOFF.md:3 "Precedence: D-026 > D-025 > D-024 > D-023 > earlier DECISIONS text"; PROTOCOL.md:27 "`plan/DECISIONS.md` D-026 > D-025 > ..."; PLAN.md:3 "D-026 wins". DECISIONS.md:1 says D-027 > D-026 > ....
- Why: D-027 explicitly supersedes D-026 items (item 2 replaces D-026 item 2, item 16 replaces D-026 item 1's length, item 21 replaces the schema exemptions). A reader who follows HANDOFF.md (the entry point) lets D-026 win in those cases. Readings: (a) the HANDOFF/PROTOCOL order is authoritative; (b) the DECISIONS.md header is.
- Fix: put D-027 first in HANDOFF.md, PROTOCOL.md "Precedence" and the PLAN.md status line.

## CR-802 [minor] PLAN.md status block and S-002 caps still describe v3.6 and a cap of 7
- PLAN.md:1 "(v3.6 ...)"; :3 "S-002: the human authorised a sixth and a seventh independent run (DEV-011, DEV-012); v3.6 (D-026) awaits run 7" (also nested `****` bold); :14 change log stops at v3.5; :76 "max 7 runs in total"; :78 "(max 7 passes)". PROTOCOL.md:17, HANDOFF.md:3, DEVIATIONS DEV-013 and state.json say plan v3.7, cap 8, run 8 pending.
- Why: the cap and the version an implementer is told to check differ between the first file read after HANDOFF and the others.
- Fix: update PLAN.md lines 1, 3, 14, 76, 78 to v3.7 / 8.

## CR-803 [major] (human) S-002's done-when cannot be reached by the agent and the recording route is not defined
- PLAN.md:81 "RISK_REGISTER has 0 open Critical/High"; premortem/RISK_REGISTER.md:5,7 R-001 and R-003 are `open — gate-dependent`; DECISIONS.md:574 (D-027 item 1) "need a human decision (accept ... or keep S-002 open)"; PROTOCOL.md:27 lists the valid statuses and `open — gate-dependent` is not one of them.
- Why: R-001 closes only at G-002 and R-003 only with human Wwise hosts, both after S-002, so the done-when is unsatisfiable unless the human sets them to `accepted (human)`. Nothing says where that answer is recorded (GATE_LOG.md? DEVIATIONS.md? the register row?) or that the status string must be changed. Without it S-004/S-005/S-003 may never start; with it, readings differ on whether the agent may tag `plan-frozen`.
- Fix: ask the human now; record it verbatim in DEVIATIONS.md (PROTOCOL says non-gate answers go there) and change the two register rows to `accepted (human)`; add `open — gate-dependent` to the PROTOCOL status list or delete it.

## CR-804 [major] S-004 and TRACEABILITY still instruct the CI behaviour that D-027 item 2 reversed
- PLAN.md:87 "the `tests` job removes dotnet from PATH and asserts `dotnet --version` fails (NFR-6)"; TRACEABILITY.md:16 NFR-6 "T-065, T-067 run with no .NET on PATH in CI". DECISIONS.md:575 "`PATH` is never stripped"; a failing `dotnet` shim goes first on PATH and the shim log must be empty.
- Why: opposite mechanisms, and S-004 is the step that writes `ci.yml`. The precedence rule resolves it only if the reader finds D-027 item 2 (which does not say where in PLAN it is cross-referenced; the S-004 header cites D-026 2 only).
- Fix: replace the S-004:87 clause with "failing dotnet shim (D-027 2)" and edit TRACEABILITY.md:16.

## CR-805 [major] Preview audio rules in `--audio-wem` mode contradict each other and name a flag that does not exist
- DECISIONS.md:591 (D-027 item 18): "in `--audio-wem` mode P = 0 and the excerpt is taken from the WEM's decoded audio only if `--preview-wem` is absent (otherwise the preview WEM is reused)"; DECISIONS.md:276 (D-010) "Without Wwise: `--audio-wem-preview PATH`, else the main WEM is reused for the preview (warning)"; D-011 (DECISIONS.md:296) has `--audio-wem-preview` and no `--preview-wem`; DECISIONS.md:275 "25 % of the song length" vs item 18 "25 % of the stem duration".
- Why: (1) `--preview-wem` is not a defined flag (`RunArgs` has `audio_wem_preview`); (2) a2rs has no WEM decoder (Wwise is absent in this mode by definition), so "excerpt taken from the WEM's decoded audio" cannot be implemented; (3) the item reads as the opposite of D-010 for the "flag absent" case. T-025 (no preview WEM given) depends on the outcome: reused main WEM with warning, or an excerpt from the stem WAV converted by Wwise (not available)? Also `Meta.preview_start`/`PreviewStartTime` for the reuse case is unstated.
- Fix: one rule: `--audio-wem` without `--audio-wem-preview` -> reuse the main WEM, warn, `PreviewStartTime` = `--preview-start` (stem seconds, P = 0); delete "decoded audio" and `--preview-wem`.

## CR-806 [major] S-018 and S-019 both claim `--review`, and S-018's Actions omit what its own evidence needs
- PLAN.md:269 (S-018 Actions) "wire the CLI end to end up to arrangement.xml; implement `apply_lead_in`...; write notes.mid, pianoroll.png, report.json"; Evidence (:271) T-023, T-027, T-071, T-072b. PLAN.md:286 (S-019 Actions) lists "`--review`" and `work/<slug>/state.json`; Outputs `a2rs/pipeline.py, a2rs/state.py`. DECISIONS.md:556 (D-026 item 4): every pipeline test of S-018/S-019 passes `--review`, and `--review` also writes `notes.json` and `report.json`. SPEC T-023 reads `notes.json`; T-071 uses "separate fresh work dirs" (`--work`); T-072b validates `notes.json`.
- Why: S-018's done-when (T-023, T-071, T-072b green) requires `--review` stopping after the XML, `notes.json` (with the original-audio time base, D-025 item 4), a `--work` directory and the provenance fields, but S-018 does not list `notes.json` or `--review`, and S-019 (which depends on S-018) is said to deliver `--review`. Also `io.atomic_write` is created in S-011 (D-027 item 20) but its test T-052 is S-019 evidence, and S-018 has no stated writer rule. Readings: (a) `--review`/`notes.json` belong to S-018; (b) to S-019, making S-018's evidence unreachable.
- Fix: S-018 Actions add "`--review` (stop after writing the five files), `notes.json`, `--work`"; S-019 keeps state.json, `--resume-from`, `fault_hook`, XML defusing, 0700; S-011 Evidence lists T-052.

## CR-807 [major] S-003's `check.js` dry-run (D-027 item 3) lacks its inputs and tooling at that point in the order
- DECISIONS.md:576 "S-003 dry-runs `check.js` against the S6 spike's reference `.psarc` (`research/spikes/S6-psarcjs-crosscheck/`) and records the layer ... S-024 writes `.sng.expected` in that layer using the vendored reader". The S6 directory holds only README.md, check.js (hard-coded `/home/claude/rs.net/...` and `/tmp/py_repacked_p.psarc`) and result.json; no `.psarc`. The reference archive is the upstream `PSARC.Tests/test_p.psarc` (S-005 fixture); its entries are `testtest_lead.sng` etc., not the `tests/expected/psarc_entries_*.json` layout. `tools/crosscheck/package-lock.json` and the `imagemagick-native` stub are S-024 outputs (PLAN.md:375); the vendored reader is a stub until S-020 (PLAN.md:139).
- Why: S-003 must run Node + psarcjs 1.3.2 (network, `npm install --ignore-scripts`, native-module stub) and produce an `entries.json` and an expected SNG for a package that is not an a2rs package, with no vendored reader. Readings: (a) use the upstream fixture plus `refs/` pyrocksmith to produce the expected layer; (b) skip the dry-run and freeze an unchecked script. The wrong layer is only discovered after the freeze (then frozen `check.js` cannot be edited, R8).
- Fix: name the input (`tests/fixtures/rsnet/.../test_p.psarc` per PATHS.md), the install commands and stub in S-003 Actions, produce the expected SNG with `refs/rocksmith` (not the vendored layer), and state how `entries.json` is derived for that archive; or move the layer check to S-024 and freeze `check.js` only with a layer parameter.

## CR-808 [major] `apply_lead_in` is placed in two modules and S-013/S-018 split the backwards-extension rule ambiguously
- DECISIONS.md:585 (D-027 item 12) "`beats.apply_lead_in` first extends the supplied grid backwards ..."; D-002 (DECISIONS.md:108) and D-024 item 2b (:498) `a2rs.pipeline.apply_lead_in`; SPEC T-027 `pipeline.apply_lead_in`; D-006 step 5 (:183) extends "at both ends (detection path only)"; D-002 `BeatGrid.beats` "covers the whole audio" (:48) vs D-027 12 "`--bpm` grids never extend backwards".
- Why: the frozen T-027 imports `pipeline.apply_lead_in`; D-027 names `beats.apply_lead_in`. S-018 owns `apply_lead_in`, S-013 owns `beats.grid`; which one extends a detection-path grid backwards when `b0 >= IBI` (step 5 says `beats.grid` already did) is stated twice with different owners, and the `BeatGrid.beats` invariant is false for `--bpm` grids with `first_beat > 0`.
- Fix: rename to `pipeline.apply_lead_in` in item 12; say the `--bpm` grid starts at `first_beat` and the invariant is "covers audio from `first_beat`"; say the extension is idempotent and lives only in `apply_lead_in`.

## CR-809 [minor] Per-case oracle WEMs point to a directory that holds the Wwise zips, not WEMs
- DECISIONS.md:583 (D-027 item 10) "`flat_guitar`, `flat_bass`, `flat_capo2` use `tests/fixtures/rsnet/src/Rocksmith2014.Audio/Wwise/` WEMs as listed in `PATHS.md`"; PLAN.md:117 copies `BWV0573.wem`/`BWV0573_preview.wem` from `IntegrationTests/project/` and `BWV0573_wwise.wem` from `Audio.Tests/`; the Wwise directory holds `wwise20xx.zip` (D-023 item 5).
- Why: wrong path; also which WEM goes to which case is not stated (D-020 :411 names `BWV0573.wem`/`BWV0573_wwise.wem` as alternatives), and the WEM size enters the BNK DIDX data, so T-066 depends on the choice. `songLength` "from the XML" differs from the WEM durations (42.48 s / 52.48 s) for hand-made XMLs.
- Fix: replace the path by "the BWV0573 WEMs under their PATHS.md names", state one WEM per case, state the XML `songLength` rule.

## CR-810 [minor] SPEC T-023 row still states the 16-bar contract and "≥ 60 notes"
- tests/SPEC.md:40 "(... D-026 item 1: fixture contract ≥ 16 bars, `--bpm 120 --first-beat 0`, ≥ 60 notes)" vs DECISIONS.md:589 (D-027 item 16) and SPEC.md:102 (20 bars); D-026 item 1 also says "73 quarter-note-grid notes" for guitar while "≥ 60 notes (a second voice may share a grid slot)" for T-023.
- Why: stale sentence in the test spec that S-003 transcribes into the frozen test; "a second voice may share a slot" contradicts the monophonic 73-slot rule and "note length 0.4 s on a 0.5 s grid".
- Fix: edit SPEC.md:40 to "20 bars, D-027 item 16" and drop the second-voice clause (73 slots already exceed 60).

## CR-811 [minor] `package.build(ids=None)` is both "drawn/reused" and "never reuses"; `load_or_draw` tuple order is unnamed
- DECISIONS.md:116 "`None` ids are drawn/reused per D-010a" vs :122 "`package.build(ids=None)` draws fresh and never reuses"; :122 returns `tuple[BnkIds, str, int]` with no field names; T-075a asserts PersistentID/MasterID from it.
- Why: two readings for whether `build(ids=None)` consults `ids.json`; and (BnkIds, persistent_id, master_id) is a guess (the other order, `master_id` int first, is excluded only by types).
- Fix: delete "reused" in row :116; document the tuple as `(ids, persistent_id, master_id)`.

## CR-812 [minor] S-013 is told to implement D-006 "steps 0-5" but T-017 needs step 6
- PLAN.md:189 "implement D-006 only (steps 0-5; x/4 time signatures; x/8 -> `InputError`)"; DECISIONS.md:184 step 6 (bar numbers, downbeats, x/8 clause) and :187-189 (unsteady warning, fewer-than-8-beats rule). SPEC T-017 asserts "downbeats every 4th beat"; T-018 asserts `BeatGridError`.
- Why: `BeatGrid.downbeats`, `unsteady` and the < 8-beats rule are outside the literal "0-5" range.
- Fix: say "D-006 in full (steps 0-6 and the two trailing rules); D-006a excluded".

## CR-813 [minor] S-025 Actions omit the `verify` stage and say "exit codes 10-13"
- PLAN.md:390 "... the post-XML `report.json` fields, exit codes 10-13"; the S-025 header (:384) and D-026 item 11 / D-025 item 15 add the `verify` stage (exit 14, package kept, flagged `verify_ok`/`verify_failed`); Evidence (:392) T-078 includes 14.
- Why: the Actions list is what a reader executes; the verify stage appears only in a version note.
- Fix: add "`verify` stage after `package`" and "exit codes 10-14" to the Actions line.

## CR-814 [minor] R7 still triggers on high/critical only, while T-054 requires zero advisories of any severity
- DECISIONS.md:448 (R7) "Dependency CVE (pip-audit) high/critical in a runtime dep"; SPEC T-054 / D-023 item 27 "zero un-waived advisories of any severity"; D-024 item 14 says R7 "likewise" but the row is unchanged.
- Why: no rule for a medium/low advisory (upgrade? waive? escalate?), and the waiver format needs the severity (D-026 item 18).
- Fix: "any advisory in a runtime or dev lock -> upgrade within lock if compatible, else waiver; escalate only high/critical".

## CR-815 [minor] D-011 still says artist and title come from the filename
- DECISIONS.md:300 "title/artist from the filename" vs DECISIONS.md:591 (D-027 item 18) "artist = `Unknown`"; ASSUMPTIONS A-012 "defaults derived from filename".
- Why: stale sentence that feeds `dlc_key` (D-010a: `alnum(artist)[:5]`), so the resulting key differs between readings.
- Fix: edit D-011 and A-012 to the item-18 defaults.

## CR-816 [minor] The strum-extension condition is circular with the T-019 example
- DECISIONS.md:261 (D-009b) "Strum extension (only for clusters of at least three onsets, D-024 item 17) ..."; SPEC T-019 "ascending strum with 35 ms gaps over 70 ms -> one cluster"; "31 ms apart not (two onsets, strum extension needs three)".
- Why: with gaps of 35 ms the 30 ms chaining never links the onsets, so no "cluster of at least three" exists before the extension is applied. Readings: (a) look ahead for a candidate run of >= 3 onsets within `strum_max` of the first, monotone, each gap <= 40 ms, then cluster it; (b) extend an already formed chain. Under (b) T-019 cannot pass. The interplay with the 30 ms chain cap, the `max_notes` overflow and a chain that is partly <= 30 ms and partly 31-40 ms (e.g. 0/25/60 ms) is unspecified.
- Fix: write the algorithm as pseudocode (look-ahead run, precedence over chaining, overflow rule).

## CR-817 [minor] S-010 fallback "reduce the grid to 12 configs" does not say which 12
- PLAN.md:241 "reduce the grid to 12 configs, log"; DECISIONS.md:339 same; the grid has 27 configs (D-005).
- Why: the subset determines the tuned `params.json` and cannot be changed after G-001 (R11); an implementer must invent the selection (e.g. drop the onset 0.4 row? random with seed 0?).
- Fix: name the 12 (or the rule, e.g. frame_threshold fixed at 0.3 plus the three onsets x four lengths) before G-001.

## CR-818 [minor] No naming convention maps T-IDs to pytest nodes, yet two rules depend on it
- DECISIONS.md:501 (D-024 item 6) S-010 runs pytest "restricted to the tests of steps whose checkpoint is `done`"; DECISIONS.md:575 `hashFiles('tests/test_*.py') != ''`; SPEC.md says only that docstrings cite IDs.
- Why: S-003 invents file and function names; S-010 and CI cannot select by step without a rule (`-k`, per-step markers, file per step). Different namings make the hashFiles glob miss files in subfolders.
- Fix: fix a rule (e.g. `tests/test_T023_*.py` or `def test_T023_...`, and a step-to-tests table generated from the Evidence lines).

## CR-819 [minor] File formats consumed by frozen code are not specified anywhere
- No schema in SCHEMAS.md for: `tests/fixtures/rsnet/PATHS.md` (D-024 item 15; `tests/helpers/paths.py` parses it; the logical names used in prose such as `integration_project`, `flat_guitar`, "four upstream fixtures" are never enumerated); per-case `project.json` (D-023 item 6 / D-025 item 14: "a2rs field names", nested layout of `Project`/`Meta`/`ArrangementInput` and `tones/` unspecified; written by S-005's harness, read by frozen `project_loader.py`); `tests/oracle/structural_cases.json` (D-027 item 23); `ParsedXml` (D-027 item 4; not in the D-024 2b module map, so its module and mutability are unknown); the CLI/function surface of `scripts/wwise_selftest.py` (S-003 stub, S-023 implementation, referenced by T-076 and `conftest.py`).
- Why: S-005, S-003 and S-023 are separate steps; each must guess the format the other writes or reads, and frozen helpers cannot be fixed afterwards.
- Fix: add one-line schemas to SCHEMAS.md (PATHS.md table columns; project.json = `asdict` of `Project` with repo-relative paths; selftest CLI `wwise_selftest.py --wav X --out Y` and exit codes) and place `ParsedXml` in `a2rs.types`.

## CR-820 [minor] `showlights.create(xml, seed)` and `PackageError` have no defined input source or raiser
- DECISIONS.md:117 `showlights.create(xml, seed) -> str`; D-014/D-011 "`--seed` affects transcription/benchmark only", D-010a IDs "never seeded"; `PackageError` (13) at :99 has no stated raiser (D-010 lists exit codes 10-13 only in S-025's step text).
- Why: `xml` is an `ET.Element` or a `Path`? where does the seed come from in the pipeline (RunArgs.seed, or fresh random)? T-074 masks fog notes so either works, but T-071-style content comparisons of the package do not.
- Fix: state types and seed source; say which failures raise `PackageError`.

## CR-821 [minor] Backend probe and `_build_info.json` ownership
- DECISIONS.md:592 (D-027 item 19) "One probe, in D-014" but D-014 (:356-361) contains no probe; used by `provenance.collect` (S-011), `results/env.json` (S-004) and CI before S-011 exists; no module named. PLAN.md:102 lists `a2rs/_build_info.json` as an S-004 output with no statement whether it is committed or git-ignored (the `.gitignore` list at :94 omits it) and `lock_sha256` is "requirements-<os>.lock" without saying which OS's lock a developer machine uses.
- Why: a committed file carries a stale commit hash and breaks T-071-style comparisons of provenance; the S-004 CI job needs the probe code before `a2rs/provenance.py` exists.
- Fix: put the probe in `scripts/write_build_info.py` or a stub-free `a2rs/_backend.py` created in S-004; state git-ignored and the lock selection rule.

## CR-822 [minor] DLC key padding rule is under-specified
- DECISIONS.md:282 "DLC key = `A2R` + alnum(artist)[:5] + alnum(title)[:5] (... upper-cased, padded with `X`) + first 8 hex chars of the audio SHA-256; length 5-30".
- Why: pad each part to 5, or the whole string to some length? The formula always yields 21 characters, so "length 5-30" and "padded" are both moot or both applicable; case of the hash part (the lower-cased filename and the tone Key use `<dlc_key lower>`). Tests only check the regex and distinctness, so either works, but the key goes into the package.
- Fix: "each part padded with `X` to 5 characters; hash part lower-case hex upper-cased with the rest".

## CR-823 [minor] Entry point and bookkeeping details
- HANDOFF.md:44-53 reading order omits plan/SCHEMAS.md, DEVIATIONS.md, plan/GATE_LOG.md and BLOCKED.md (the last is a RESOLVED file kept at root: BLOCKED.md:1). PROTOCOL.md:7 "implementers start at the first step whose status is not `done`" while `.checkpoints/state.json` has no entries for S-003, S-010-S-024, S-030-S-033 and S-002 itself is `in_progress` (so the first non-done step is S-002, a reviewer step).
- Why: an implementer cannot tell whether "not done" includes absent keys, nor that a RESOLVED BLOCKED.md at the root is not a stop sign (PROTOCOL says BLOCKED.md means "stop").
- Fix: say "absent = pending; start at S-004 once S-002 is done"; rename or move the resolved BLOCKED.md into DEVIATIONS.md.

## CR-824 [minor] Manifest path base and a garbled Inputs line
- PLAN.md:125, :453, HANDOFF.md:23 `sha256sum -c tests/FROZEN_MANIFEST.sha256`: the base directory for paths inside `tests/oracle/ORACLE_MANIFEST.sha256` and `tests/fixtures/rsnet/MANIFEST.sha256` (repo root or the manifest's folder) is not stated; HANDOFF implies repo root.
- PLAN.md:352 (S-023 Inputs) "`the four `wwise20*.zip` fixtures (per `PATHS.md`)` templates (MIT; copied in S-005)" is a broken sentence and does not say the destination is `a2rs/_vendor/wwise_templates/` (that is Action 0).
- Fix: "paths are repo-root-relative; run from the repo root"; repair the Inputs line.

---

**Total items: 24 (CR-801 .. CR-824).** Blocking 0; major 7 (CR-801, 803, 804, 805, 806, 807, 808); minor 17. Items marked (human): CR-803.
