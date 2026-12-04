# Mechanical check, pass 5 (MC-5xx)

Scope: plan v3.4 on branch `review/plan-v3`, commit 1e2a5f5. Plan files were not edited; this file is the only output written to the repository.

Scripted check (not a fresh-context agent). Under the precedent of plan/MECHANICAL_CHECK_PASS3.md and DEV-008, a scripted pass does not count toward the independent-run cap in plan/PROTOCOL.md.

Reference conventions applied as in plan/PROTOCOL.md "Reference conventions": `A..B` = every defined ID in the span (including lettered variants); a bare `T-053`/`T-072` = all lettered variants; gap step IDs are reserved; historical logs excluded (`COLD_READ*.md`, `MECHANICAL_CHECK*.md`, `REVIEW.md`, `premortem/round-*.md`); `rocksmith/…` and `res/…` = `a2rs/_vendor/…`; `work/`, `out/`, `refs/`, `results/` are runtime directories; register statuses per PROTOCOL.

## Scripts and outputs

- `/tmp/mc5/common.py` (loaders, ID scanner, range expansion; shared)
- `/tmp/mc5/check01_tests.py` to `/tmp/mc5/check11_dataclass.py` (one per numbered check)
- `/tmp/mc5/run_all.py` (runs checks 1-11 and calls `/tmp/mc5/aggregate.py`, which writes this file)
- `/tmp/mc5/d002_block.py` and `/tmp/mc5/d002_extracted.py` (D-002 code block extraction used by check 11)
- Per-check JSON: `/tmp/mc5/out/check01.json` to `/tmp/mc5/out/check11.json`; run log `/tmp/mc5/out/run.log`; path rows `/tmp/mc5/out/check05_rows.json`

## Input hashes (sha256, first 12 hex)

plan/PLAN.md 152bb5e53073, plan/PROTOCOL.md 62e1c108e5b7, plan/DECISIONS.md 2df00828cb9f, tests/SPEC.md 9ec0d3d6be5d, plan/TRACEABILITY.md c12de6d02848, plan/ASSUMPTIONS.md 8f9fb2fe03fc, premortem/RISK_REGISTER.md bc5b26756c68, research/claims.json 0db5ccf3cc62, .checkpoints/state.json 4581055ee5c0, HANDOFF.md e8ff9d67e55c.

## Result

**Total failures: 26** (failing references; 19 distinct defects, grouped under Root causes below). Per check: 01=0, 02=0, 03=2, 04=0, 05=7, 06=0, 07=9, 08=0, 09=3, 10=0, 11=5.

Checks with zero failures: 01, 02, 04, 06, 08, 10.

## Failures

| ID | Check | Where (file:line) | Failing reference | Reason |
|---|---|---|---|---|
| MC-501 | 3 | premortem/RISK_REGISTER.md:5 | `C-008 'unverified'` | prose status differs from claims.json (verified) |
| MC-502 | 3 | plan/PROTOCOL.md:17 ('Rounds and counts'); DEVIATIONS.md:35 (DEV-008) | `mechanical passes 3-4` | PROTOCOL counts every MECHANICAL_CHECK pass toward the cap of 5, but ['plan/MECHANICAL_CHECK_PASS3.md', 'plan/MECHANICAL_CHECK_PASS4.md'] are scripted, and DEV-008 says scripted runs do not count and cites PROTOCOL.md for that rule, which PROTOCOL.md does not contain; state.json/PLAN 'independent runs 1-4 done' is therefore unsupported for the mechanical kind (2 fresh-context runs) |
| MC-503 | 5 | plan/DECISIONS.md:461 | `.github/workflows/results.yml` | path does not exist, is not a step Output, and is not runtime/convention-exempt |
| MC-504 | 5 | plan/DECISIONS.md:478 | `tools/crosscheck/check.js` | path does not exist, is not a step Output, and is not runtime/convention-exempt |
| MC-505 | 5 | plan/PLAN.md:131 | `tools/crosscheck/check.js` | path does not exist, is not a step Output, and is not runtime/convention-exempt |
| MC-506 | 5 | plan/PLAN.md:225 | `.github/workflows/results.yml` | path does not exist, is not a step Output, and is not runtime/convention-exempt |
| MC-507 | 5 | plan/SCHEMAS.md:30 | `.github/workflows/results.yml` | path does not exist, is not a step Output, and is not runtime/convention-exempt |
| MC-508 | 5 | tests/SPEC.md:59 | `tools/crosscheck/check.js` | path does not exist, is not a step Output, and is not runtime/convention-exempt |
| MC-509 | 5 | tests/SPEC.md:61 | `package/<case>/gamexblocks/nsongs/<key>.xblock` | path does not exist, is not a step Output, and is not runtime/convention-exempt |
| MC-510 | 7 | premortem/RISK_REGISTER.md:5 | `R-001` | status 'mitigated' is not in the PROTOCOL vocabulary |
| MC-511 | 7 | premortem/RISK_REGISTER.md:7 | `R-003` | status 'mitigated' is not in the PROTOCOL vocabulary |
| MC-512 | 7 | premortem/RISK_REGISTER.md:8 | `R-004` | status 'mitigated' is not in the PROTOCOL vocabulary |
| MC-513 | 7 | premortem/RISK_REGISTER.md:9 | `R-005` | status 'mitigated' is not in the PROTOCOL vocabulary |
| MC-514 | 7 | premortem/RISK_REGISTER.md:13 | `R-009` | status 'mitigated' is not in the PROTOCOL vocabulary |
| MC-515 | 7 | premortem/RISK_REGISTER.md:14 | `R-010` | status 'open (human)' is not in the PROTOCOL vocabulary |
| MC-516 | 7 | premortem/RISK_REGISTER.md:15 | `R-011` | status 'mitigated' is not in the PROTOCOL vocabulary |
| MC-517 | 7 | premortem/RISK_REGISTER.md:16 | `R-012` | status 'mitigated' is not in the PROTOCOL vocabulary |
| MC-518 | 7 | premortem/RISK_REGISTER.md:18 | `R-014` | status 'mitigated' is not in the PROTOCOL vocabulary |
| MC-519 | 9 | plan/DECISIONS.md:100 (D-002 table) vs :497 (D-024 item 27) | `validate.check max_fret: D-002 = 24 / text = 22` | default value differs (D-024 wins by precedence; the D-002 row is the defect) |
| MC-520 | 9 | plan/DECISIONS.md:90-109 (D-002 table) | `a2rs.provenance.collect` | no signature row in the D-002 table (D-023 item 2 / D-024 item 31 states 'provenance.collect(...)') |
| MC-521 | 9 | plan/DECISIONS.md:434 (D-023 item 2) and :473 (D-024 item 2b); D-002 table lines 90-109 | `a2rs.params.load` | function named in D-023 item 2 / D-024 2b (stub in S-003) has no D-002 row (not in the requested list; same gap) |
| MC-522 | 11 | plan/DECISIONS.md:64 (D-002 block line 42) | `scroll_speed: float = 1.3; priority: int = 0; bass...` | continuation line of a one-line class body is not valid Python (IndentationError) |
| MC-523 | 11 | plan/DECISIONS.md:67 (D-002 block line 45) | `volume_main: float; volume_preview: float   # D-01...` | continuation line of a one-line class body is not valid Python (IndentationError) |
| MC-524 | 11 | plan/DECISIONS.md:72 (D-002 block line 50) | `preview_start: float; arrangement_name: str   # "L...` | continuation line of a one-line class body is not valid Python (IndentationError) |
| MC-525 | 11 | plan/DECISIONS.md:73 (D-002 block line 51) | `version: str; artist_sort: str; title_sort: str; a...` | continuation line of a one-line class body is not valid Python (IndentationError) |
| MC-526 | 11 | plan/DECISIONS.md:66 (class Project; Meta defined at :71) | `Project.meta: Meta` | forward reference: name 'Meta' is not defined when the block is executed without 'from __future__ import annotations' (Project is defined before Meta) |

## Root causes (19 distinct defects behind the 26 failing references)

1. **Stale claim status in the risk register.** R-001's root cause reads "C-008 unverified"; `research/claims.json` has C-008 verified (S-001, SPEC.md:5). (MC-501)
2. **Mechanical run count.** `plan/PROTOCOL.md:17` counts every MECHANICAL_CHECK pass toward the cap of 5. Passes 3 and 4 are scripted (their own headers say so), and `DEVIATIONS.md:35` (DEV-008) says scripted runs do not count, citing PROTOCOL.md for that rule, which PROTOCOL.md does not state. The statement "independent runs 1-4 done" (`.checkpoints/state.json` `awaiting`, `plan/PLAN.md:3`, DEV-009) is supported for pre-mortem (4) and cold read (4), but for the mechanical kind only two passes are fresh-context. (MC-502)
3. **S-010 Outputs omit the workflow it writes.** `.github/workflows/results.yml` is named as an S-010 output in the S-010 header (`plan/PLAN.md:225`), D-023 item 26 (`plan/DECISIONS.md:461`) and `plan/SCHEMAS.md:30`, but not in the S-010 Outputs line (`plan/PLAN.md:235`). (MC-503, MC-506, MC-507)
4. **S-003 Outputs omit the frozen cross-check script.** `tools/crosscheck/check.js` is written and frozen in S-003 (D-024 item 8, `plan/DECISIONS.md:478`; `plan/PLAN.md:131`; SPEC T-068 at `tests/SPEC.md:59`), but the S-003 Outputs line (`plan/PLAN.md:141`) lists only `a2rs/**`, `tests/**` and `freeze.yml`. Its hash would be in FROZEN_MANIFEST with no step declaring the file. (MC-504, MC-505, MC-508)
5. **Unprefixed oracle path.** T-073 gives `package/<case>/gamexblocks/nsongs/<key>.xblock` with no `tests/oracle/` prefix anywhere on the row, and the protocol's short-path convention covers only `rocksmith/` and `res/`. (MC-509)
6. **Risk statuses outside the PROTOCOL vocabulary.** Eight rows read a plain `mitigated` (R-001, R-003, R-004, R-005, R-009, R-011, R-012, R-014), which is neither `mitigated … awaiting independent confirmation` nor `mitigated (confirmed in run N)`. R-010 reads `open (human)`, which is not `open`. (MC-510 to MC-518)
7. **Validator default in the D-002 table.** `a2rs.validate.check` has `max_fret: int = 24` (`plan/DECISIONS.md:100`); D-024 item 27 (`plan/DECISIONS.md:497`) says 22. Precedence makes the D-002 row the defect. (MC-519)
8. **Functions named in the stub list but absent from the D-002 table.** `a2rs.provenance.collect` (named at `:434` and `:501`) and `a2rs.params.load` (named at `:434` and `:473`). The first is in the requested list. The second is not, and is counted for the same reason. (MC-520, MC-521)
9. **D-002 code block is not valid Python.** Four continuation lines sit under one-line class bodies (`plan/DECISIONS.md:64, :67, :72, :73`), so the block raises IndentationError at line 42 (first reported by `ast.parse`). Separately, `Project` (`:66`) annotates `meta: Meta` before `Meta` is defined (`:71`), so the block raises NameError unless `from __future__ import annotations` is added. The field order itself is valid. (MC-522 to MC-526)

## Notes (not failures)

**(1) T-IDs exist in SPEC; every SPEC test referenced by a step or TRACEABILITY** — 0 failure(s)
- 57 defined T-IDs (54 base, 57 with variants); 26 in-scope docs scanned
- ranges covering >8 IDs: plan/PLAN.md:142 range T-001..T-078 covers 57 IDs; plan/TRACEABILITY.md:19 range T-001..T-078 covers 57 IDs
- IDs referenced only through a range (not named): ['T-010', 'T-011', 'T-012', 'T-014', 'T-015', 'T-016', 'T-040', 'T-041', 'T-042', 'T-043', 'T-060', 'T-061', 'T-062']

**(2) S-/D-/A-/R-/C-/DEV-/G- references resolve; D-023/D-024 item references** — 0 failure(s)
- gap declaration plan/PROTOCOL.md:28 names S-015 (exempt: convention text)
- D-023 items: ['30', '31', '32'] (count 32); D-024 items: count 33 incl. ['2b']
- item references checked: 76
- bare 'D-02x N' (no word item) references: 17; unresolved: 0
- range references skipped (cover defined IDs only): 12

**(3) prose counts (54/57, 25 steps, 3 gates, claims, risk series, run counts)** — 2 failure(s)
- SPEC section counts: {'Unit': 17, 'Integration': 9, 'Package verification and oracles (`a2rs verify`; automated proxy for SC-2/SC-3)': 15, 'Operational / security / performance': 12, 'Offline benchmark (unknown outcome — procedure frozen, value not frozen)': 4}
- base IDs 54, variants 57; PLAN.md:10 and SPEC.md:94 say 54/57 with split 17/9/15/12/4
- claims.json: 39 claims, status counts {'verified': 18, 'corroborated': 11, 'single-source': 4, 'refuted': 2, 'unverified': 4}
- status words in research/rounds/round-1.md not compared: dated round-1 snapshot, correct when written
- author R-001..R-017: 17 expected, 17 present
- R-101..R-145: 45 expected, 45 present
- R-201..R-222: 22 expected, 22 present
- R-301..R-321: 21 expected, 21 present
- R-401..R-419: 19 expected, 19 present
- R-401..R-419 severities in register: {'High': 3, 'Medium': 10, 'Low': 6} (round-8 summary says 0 Critical, 3 High)
- cold-read passes present: 4 (state.json coldread.passes = 4)
- mechanical-check passes present: 4 in 3 files
- mechanical files that declare themselves scripted: ['plan/MECHANICAL_CHECK_PASS3.md', 'plan/MECHANICAL_CHECK_PASS4.md']

**(4) PLAN.md dependencies acyclic; glance order topological** — 0 failure(s)
- glance list has 25 steps
- acyclic check over 25 steps: ok
- glance position S-010: 13; S-010 deps ['S-004', 'S-012', 'S-013', 'S-016', 'S-018']
- glance position S-018: 12; S-010 deps ['S-004', 'S-012', 'S-013', 'S-016', 'S-018']
- S-010 depends on S-018 in body and glance: True

**(5) backticked repo paths exist, are step Outputs, or are exempt** — 7 failure(s)
- backticked path tokens examined: 513 (from 492 spans)
- classes: {'ok:exists': 27, 'ok:step Output': 169, 'unanchored bare name': 224, 'ok:exempt': 86, 'UNCOVERED': 7}
- unanchored bare names (not repo-path checkable, not failures): ['.flat', '.fsproj', '.npz', 'Attributes.fs', 'AttributesCreation.fs', 'BLOCKED.md', 'BWV0573.wem', 'BWV0573_wave.wav', 'BWV0573_wwise.wem', 'COLD_READ*.md', 'COLD_READ.md', 'COLD_READ_PASS3.md', 'COLD_READ_PASS4.md', 'FROZEN_MANIFEST.sha256', 'GATE_LOG.md', 'GENERATOR.md', 'LufsMeter.fs', 'MANIFEST.md', 'MECHANICAL_CHECK*.md', 'MECHANICAL_CHECK.md', 'Midi.fs', 'ORACLE_MANIFEST.sha256', 'PATCHES.md', 'PATHS.md', 'REVIEW.md', 'SoundBank.fs', 'VENDORED.md', 'Volume.fs', 'Wwise.fs', 'WwiseFinder.fs', '_p.psarc', 'annotation.zip', 'arr_bass_RS2.xml', 'arr_lead_RS2.xml', 'arrangement.xml', 'audio_mono-mic.zip', 'audio_padded.wav', 'audit.yml', 'auto_showlights.xml', 'benchmark.py', 'benchmark_checks.py', 'check.js', 'claims.json', 'conftest.py', 'cover.png', 'crosscheck.yml', 'crypto.py', 'default_tone_bass.json', 'default_tone_guitar.json', 'drift.py', 'errors.py', 'events_raw.json', 'final_runs.json', 'gen_xsd.py', 'global.json', 'guitarset_index_summary.json', 'ids.json', 'instrumental.xml', 'instrumental_capo.xml', 'integration_project.json', 'make_fixtures.py', 'make_oracle_xml.py', 'make_stub_wem.py', 'masks.py', 'metadata.yaml', 'model_output.npz', 'notes.json', 'notes.mid', 'out', 'package-lock.json', 'packages.lock.json', 'packed_mac.sng', 'packed_pc.sng', 'params.json', 'partially_compressed_test_p.psarc', 'pianoroll.png', 'project.json', 'project_loader.py', 'psarc.py', 'refine.py', 'report.json', 'result.json', 'results.yml', 'round-2-independent.md', 'round-4-independent.md', 'round-6-independent.md', 'round-8-independent.md', 'rsenumerable_*.flat', 'rsenumerable_root.flat', 'rsenumerable_song.flat', 'sng.py', 'state.json', 'test.bnk', 'test.xblock', 'test_p.psarc', 'testtest_lead.sng', 'types.py', 'unpacked.sng', 'validate.py', 'volatile_fields.json', 'wwise20XX.zip']

**(6) JSON parses; state.json vs PROTOCOL checkpoint schema** — 0 failure(s)
- JSON files parsed: 15: ['.checkpoints/state.json', 'research/claims.json', 'research/spikes/S1-python-resolve/resolve-py3.10-linux.json', 'research/spikes/S1-python-resolve/resolve-py3.11-linux.json', 'research/spikes/S10-beat-track/result.json', 'research/spikes/S10-beat-track/result_compare.json', 'research/spikes/S10-beat-track/result_drift.json', 'research/spikes/S10-beat-track/result_refine.json', 'research/spikes/S3-basic-pitch-synthetic/result.json', 'research/spikes/S5-pyrocksmith-real-fixtures/result-py3.11.json', 'research/spikes/S5-pyrocksmith-real-fixtures/result.json', 'research/spikes/S6-psarcjs-crosscheck/result.json', 'research/spikes/S8-datasets/guitarset_index_summary.json', 'research/spikes/S9-instrumental-xsd/result.json', 'tests/fixtures/rsnet/integration_project.json']
- benchmark.f1 not yet written (set only by S-010; not a mismatch)
- steps recorded: ['S-000', 'S-001', 'S-002', 'S-004', 'S-005', 'S-025']; done: ['S-000', 'S-001']
- steps absent from state.json (implicitly pending): ['S-003', 'S-010', 'S-011', 'S-012', 'S-013', 'S-014', 'S-016', 'S-017', 'S-018', 'S-019', 'S-020', 'S-021', 'S-022', 'S-023', 'S-024', 'S-030', 'S-031', 'S-032', 'S-033']
- phase keys: ['0', '1', '2', '3', '4', '5']

**(7) risk-register statuses in the PROTOCOL vocabulary** — 9 failure(s)
- risk rows: 124
- status values seen: 45 x mitigated in v3.1 — awaiting independent confirmation (S-002 round 2); 22 x mitigated in v3.2 — awaiting independent confirmation; 21 x mitigated in v3.3 — awaiting independent confirmation; 19 x mitigated in v3.4 — awaiting independent confirmation; 8 x mitigated; 7 x residual; 1 x open (human); 1 x superseded by D-020
- vocabulary (PROTOCOL.md): open | residual | mitigated … awaiting independent confirmation | mitigated (confirmed in run N) | superseded by D-nnn | accepted (human)

**(8) exit codes in SPEC agree with DECISIONS** — 0 failure(s)
- DECISIONS exit table: {0: 'ok', 1: 'unexpected error', 2: 'bad input (`InputError`)', 3: 'beat grid failure', 4: 'range failure', 5: 'no notes', 7: 'quality proxy hard-fail', 10: 'arrangement validation error', 11: 'Wwise not found', 12: 'Wwise failed/timed out', 13: 'package build failed', 14: 'verify failed'}
- error class codes (D-002): {'InputError': 2, 'BeatGridError': 3, 'RangeError': 4, 'NoNotesError': 5, 'QualityError': 7, 'ValidationError': 10, 'WwiseNotFound': 11, 'WwiseFailed': 12, 'PackageError': 13, 'VerifyError': 14}
- SPEC exit-code statements checked: 2

**(9) D-002 signatures vs D-023/D-024 text** — 3 failure(s)
- a2rs.pipeline.apply_lead_in: D-002 (grid, events, audio_mode: Literal["wwise","wem"], audio_offset: float = 0.0, drop_early: bool = False) -> LeadIn | D-024 item 3: (grid, events, audio_mode: Literal["wwise","wem"], audio_offset: float = 0.0, drop_early: bool = False)
- a2rs.validate.check: D-002 (xml: ET.Element, max_fret: int = 24, capo: int = 0, dlc_key: str | None = None) -> list[Issue] | D-024 item 27: (..., max_fret: int = 22, ...)
- a2rs.arrangement.build: D-002 (fretted: list[list[FretNote]], grid, tuning, capo, meta, song_length, max_fret=22, tone_key: str = "Tone_A") -> ET.Element | D-023 item 16: (fretted: list[list[FretNote]], grid, tuning, capo, meta, song_length, max_fret=22, tone_key: str = "Tone_A")
- a2rs.package.build: D-002 (project: Project, out_dir: Path, ids: BnkIds | None = None) -> Path | D-024 item 4: (project, out_dir, ids: BnkIds | None = None)
- a2rs.clean.run: D-002 (events, instrument, tuning, max_fret, capo, auto_tuning, params: TranscribeParams, strict: bool = False) -> CleanResult | D-023 item 15: (..., strict: bool = False)
- a2rs.pipeline.run: D-002 row present: (args: RunArgs, fault_hook=None) -> Path
- a2rs.params.load: D-002 row ABSENT from D-002 table

**(10) no SPEC row combines --resume-from with --events-json** — 0 failure(s)
- SPEC table rows: 57; rows naming --events-json or --resume-from: [41, 42, 74]

**(11) D-002 dataclass block is valid Python; field order valid** — 5 failure(s)
- ast.parse on the D-002 block: IndentationError at block line 42: unexpected indent; continuation sites: [42, 45, 50, 51]
- dataclass field order (= marks a default), executed with future annotations: NoteEvent(onset, offset, midi, velocity, bend_cents=); FretNote(event, string, fret); BeatGrid(beats, downbeats, ts, unsteady, lead_in); Issue(code, severity, message, time); Check(id, passed, detail); VerifyReport(ok, checks); BankIds(soundbank_id, file_id, sound_id, parent_bus_id, action_id); BnkIds(main, preview); CleanResult(events, tuning, dropped, dropped_fraction, warnings); FretResult(groups, total_cost, dropped, warnings); ArrangementInput(xml, tone, persistent_id, master_id, route_mask, scroll_speed=, priority=, bass_picked=, tuning_pitch=); Project(meta, arrangements, wem_main, wem_preview, volume_main, volume_preview); LeadIn(pad_s, offset_s, dropped_early, grid, events); Meta(artist, title, album, year, dlc_key, art, preview_start, arrangement_name, version, artist_sort, title_sort, album_sort, builder_version, author, app_id); TranscribeParams(onset_threshold, frame_threshold, minimum_note_length_ms, melodia_trick=, multiple_pitch_bends=)
- non-default-after-default: none (dataclass creation raised no TypeError)
## Observations (not counted as failures)

- `plan/PROTOCOL.md:28` names S-015 inside the gap declaration. Treated as convention text, not a reference to a step.
- Check (1): T-010, T-011, T-012, T-014, T-015, T-040, T-041, T-042, T-060 and T-061 are named only through ranges. The S-003 range `T-001..T-078` (`plan/PLAN.md:142`, `plan/TRACEABILITY.md:19`) covers all 57 IDs, so the check passes by the convention, but it does not show per-test ownership.
- Check (5): `a2rs/**` (S-003) covers `a2rs/_build_info.json` (written by the S-004 build, D-023 item 23) and `a2rs/_vendor/VENDORED.md` (written by S-020). Both pass, but no step's Outputs names them.
- Check (5): 224 occurrences of unanchored bare file names (for example `report.json`, `state.json`, `PATCHES.md`, `ids.json`) are not resolved to repo paths; they are reported as unchecked, not as failures.
- Check (5): exempt classes are runtime directories (`work/`, `out/`, `results/`, `refs/`), upstream Rocksmith2014.NET paths, PSARC/archive-internal names, external and scratch paths, and git branch names. Each exemption is named in `/tmp/mc5/check05_paths.py`.
- Check (6): 19 steps have no entry in `.checkpoints/state.json` (implicitly pending). `benchmark.f1` is unset; S-010 writes it. Neither is a schema mismatch.
- Check (3): `research/rounds/round-1.md:15` (C-020/C-021 "unverified") is not compared. It is a dated round-1 snapshot, correct when written.
- Check (3): the S-002 done-when (`plan/PLAN.md:81`, "highest-numbered MECHANICAL_CHECK*.md = 0 failures") is not met. `plan/MECHANICAL_CHECK_PASS4.md` reports 23 failures and this pass reports 26.
- Check (9): `RunArgs` (D-023 item 13; module map D-024 2b) has no D-002 row. It is a dataclass type, not a function, so it is not counted.
- Check (8): SPEC T-050 (exit 11 and 12) agrees with the single exit table (WwiseNotFound 11, WwiseFailed 12). All error-class codes agree with the table.
- Check (4): the glance order is topological. S-010 (position 13) follows S-018 (position 12), and the body and glance agree on S-010's dependencies.
- Check (11): executed with `from __future__ import annotations`, no non-default field follows a default, and `ArrangementInput` matches the order in D-024 item 4.

## Status of this pass

This pass is scripted. Under PASS3 and DEV-008 it does not count as an independent reviewer run and does not change the S-002 run count. Plan files were not edited. The only file written in the repository is this report.

