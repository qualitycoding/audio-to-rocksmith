# Mechanical check, pass 4 (MC-4xx)

Scope: plan v3.3 on branch review/plan-v3, run as a script-based mechanical check (not a fresh-context agent). Plan files were not edited. Reference conventions applied as in plan/PROTOCOL.md "Reference conventions". Excluded logs: plan/COLD_READ.md, plan/COLD_READ_PASS3.md, plan/COLD_READ_PASS4.md, plan/MECHANICAL_CHECK.md, plan/MECHANICAL_CHECK_PASS3.md, plan/MECHANICAL_CHECK_PASS4.md, plan/REVIEW.md, premortem/round-1.md, premortem/round-2-independent.md, premortem/round-4-independent.md, premortem/round-6-independent.md, premortem/round-8-independent.md. Scanned: plan/*.md (non-excluded), HANDOFF.md, DEVIATIONS.md, tests/SPEC.md, premortem/RISK_REGISTER.md. Research notes and the run-directory files are not scanned.

Scripts: `/tmp/mc4/mc4_check.py` (all nine checks; run as `python3 /tmp/mc4/mc4_check.py --write <path>`).

Snapshot: git HEAD `a667e40` (branch review/plan-v3). Hashes (sha256, first 12 hex) of the inputs read: plan/PLAN.md dbf14d513a23, plan/PROTOCOL.md 604e1beebc7b, plan/DECISIONS.md 684eb9e85ec8, tests/SPEC.md be681e675035, plan/TRACEABILITY.md c12de6d02848, plan/ASSUMPTIONS.md 8f9fb2fe03fc, premortem/RISK_REGISTER.md eebf180cde70, research/claims.json 0db5ccf3cc62, .checkpoints/state.json 3a59edcd417f.
Run-4 artefacts (plan/COLD_READ_PASS4.md, premortem/round-8-independent.md) were committed at 08:30 UTC while this check ran; they are excluded from reference checks but used by check 3.

**Total failures: 23** (per check: 1=0, 2=0, 3=6, 4=0, 5=7, 6=8, 7=0, 8=1, 9=1).

## Failures

| ID | Check | Exact reference | Location | Finding |
|---|---|---|---|---|
| MC-401 | 3 | `premortem.rounds` | .checkpoints/state.json | state says 3; 4 independent pre-mortem run files exist |
| MC-402 | 3 | `cold read passes 1–2` | plan/PROTOCOL.md | prose says cold read passes 1–2; state coldread.passes=3; files ['COLD_READ.md', 'COLD_READ_PASS3.md', 'COLD_READ_PASS4.md'] |
| MC-403 | 3 | `coldread.passes` | .checkpoints/state.json | state says 3; the highest cold-read pass file is PASS4 (['COLD_READ_PASS3.md', 'COLD_READ_PASS4.md']) |
| MC-404 | 3 | `19 IDs R-4xx` | premortem/RISK_REGISTER.md; plan/PLAN.md header | premortem/round-8-independent.md (run 4) names R-401, R-402, R-403, R-404, R-405, R-406, R-407, R-408, R-409, R-410, R-411, R-412, R-413, R-414, R-415, R-416, R-417, R-418, R-419; the register has no R-4xx rows, its header still says "independent runs 1–3", and the PLAN risk-series prose lists no R-4xx series |
| MC-405 | 3 | `mechanical passes 1–2` | plan/PROTOCOL.md | prose says mechanical passes 1–2; files present ['MECHANICAL_CHECK.md', 'MECHANICAL_CHECK_PASS3.md', 'MECHANICAL_CHECK_PASS4.md'] include a pass-3 record (prose is stale) |
| MC-406 | 3 | `with codes E001–E013, W001–W003` | plan/PLAN.md:252 | step S-017 names W001–W003; D-018 defines W001–W003 plus W004 (EbeatAfterSongLength) and D-023 item 30 says W001–W004 are all implemented |
| MC-407 | 5 | `results/final_runs.log` | plan/DECISIONS.md:293; plan/DECISIONS.md:461; plan/PLAN.md:225; plan/SCHEMAS.md:17 | repo path is neither present, under a2rs/ or tests/helpers/, nor declared in any step Outputs field |
| MC-408 | 5 | `work/bench/` | plan/DECISIONS.md:313 | repo path is neither present, under a2rs/ or tests/helpers/, nor declared in any step Outputs field |
| MC-409 | 5 | `tools/crosscheck/package-lock.json` | plan/DECISIONS.md:434; plan/PLAN.md:363 | repo path is neither present, under a2rs/ or tests/helpers/, nor declared in any step Outputs field |
| MC-410 | 5 | `.github/workflows/results.yml` | plan/DECISIONS.md:461; plan/PLAN.md:225; plan/SCHEMAS.md:30 | repo path is neither present, under a2rs/ or tests/helpers/, nor declared in any step Outputs field |
| MC-411 | 5 | `refs/` | plan/PLAN.md:97; plan/PLAN.md:112; plan/PLAN.md:295; plan/PLAN.md:312; plan/PROTOCOL.md:28 | repo path is neither present, under a2rs/ or tests/helpers/, nor declared in any step Outputs field |
| MC-412 | 5 | `.github/workflows/audit.yml` | plan/PLAN.md:363 | repo path is neither present, under a2rs/ or tests/helpers/, nor declared in any step Outputs field |
| MC-413 | 5 | `out/fixtures/` | plan/PLAN.md:403 | repo path is neither present, under a2rs/ or tests/helpers/, nor declared in any step Outputs field |
| MC-414 | 6 | `benchmark.f1` | .checkpoints/state.json | PROTOCOL.md lists benchmark.f1; key absent (S-010 not run; value not yet written) |
| MC-415 | 6 | `gates.G-001` | .checkpoints/state.json | value is null; PROTOCOL.md schema is {decision, date, record} and has no null form |
| MC-416 | 6 | `gates.G-002` | .checkpoints/state.json | value is null; PROTOCOL.md schema is {decision, date, record} and has no null form |
| MC-417 | 6 | `steps.S-002` | .checkpoints/state.json | keys ['notes', 'status'] != status/date/notes (missing: ['date']) |
| MC-418 | 6 | `steps.S-004` | .checkpoints/state.json | keys ['notes', 'status'] != status/date/notes (missing: ['date']) |
| MC-419 | 6 | `steps.S-005` | .checkpoints/state.json | keys ['notes', 'status'] != status/date/notes (missing: ['date']) |
| MC-420 | 6 | `steps.S-025` | .checkpoints/state.json | keys ['notes', 'status'] != status/date/notes (missing: ['date']) |
| MC-421 | 6 | `oracle.mode = "generated"` | plan/PLAN.md:121 | S-005 checkpoint writes a value outside the PROTOCOL.md enum pending\|exact\|structural (D-020 uses "structural"; "generated" is not in the schema) |
| MC-422 | 8 | `T-032 (5 % with --strict -> RangeError)` | tests/SPEC.md T-032 vs plan/DECISIONS.md D-023 item 15 | D-023 item 15 raises RangeError only when dropped/n > 0.05 with --strict; 5 % (= 0.05) does not exceed it, so T-032 expects an exit-4 trigger that D-023 does not produce. D-007 (line ~189) states the strict limit as 1 %, a third value. |
| MC-423 | 9 | `arrangement.build` | plan/DECISIONS.md:450 (D-023) vs D-002 table `a2rs.arrangement.build` | parameter lists differ. D-023: (fretted: list[list[FretNote]], grid, tuning, capo, meta, song_length, max_fret=22, tone_key: str = "Tone_A") ; D-002 table: (fretted: list[list[FretNote]], grid, tuning, capo, meta, song_length, max_fret=22, tone_key="Tone_A") |

## Pass notes (checks that passed, with the figures used)

- [1] 57 defined test rows; 57 test IDs covered by PLAN step sections; 57 by TRACEABILITY.md
- [2] plan/PROTOCOL.md:27 range S-006..S-009 covers no defined ID (gap or empty span)
- [2] plan/PROTOCOL.md:27 range S-026..S-029 covers no defined ID (gap or empty span)
- [2] reference tallies: A=68, C=119, D=448, D-023 item=71, DEV=17, G=113, R=173, S=457, range=11, reserved gap ID=1
- [2] D-023 items present: True (32 items)
- [3] tests/SPEC.md: 54 base IDs, 57 rows with lettered variants; by category {'unit': 17, 'integration': 9, 'package/oracle': 15, 'operational/security/perf': 12, 'benchmark': 4}
- [3] plan/PLAN.md:10 test-count prose matches (54/57; 17/9/15/12/4)
- [3] tests/SPEC.md:95 test-count prose matches (54/57; 17/9/15/12/4)
- [3] plan/PLAN.md:11 steps=25, gates=3 match
- [3] PROTOCOL.md gap list matches computed gaps [6, 7, 8, 9, 15, 26, 27, 28, 29]
- [3] risk register: 105 rows; series prose "R-001..R-017 author; R-101..R-145, R-201..R-222, R-301..R-321 independent"
- [3] .checkpoints/state.json research.claims matches research/claims.json (39 claims)
- [3] plan/PLAN.md:244 validator warning range W001–W004 matches D-018
- [4] 25 step bodies, 25 glance entries, cycles=0
- [4] glance order: S-000 S-001 S-002 S-004 S-005 S-003 S-011 S-012 S-013 S-014 S-016 S-010 S-017 S-018 S-019 S-020 S-021 S-022 S-023 S-024 S-025 S-030 S-031 S-032 S-033
- [5] backticked tokens by category: a2rs-rule=37, bare artefact name (not a repo path)=180, bare name present in repo=24, declared=74, exists=18, fail=17, helpers-rule=14, upstream-relative or non-repo path=41
- [5] skipped, upstream-relative (map to tests/fixtures/rsnet/ per D-023 item 5): ./out, .cache/Windows/SFX, Audio.Tests/BWV0573_flac.flac, Audio.Tests/BWV0573_vorbis.ogg, Audio.Tests/BWV0573_wave.wav, Audio.Tests/BWV0573_wwise.wem, DLCProject.Tests/test.bnk, IntegrationTests/project/BWV0573.wem, IntegrationTests/project/BWV0573_preview.wem, IntegrationTests/project/arr_bass_RS2.xml, IntegrationTests/project/arr_lead_RS2.xml, IntegrationTests/project/cover.png, IntegrationTests/psarc/test_p.psarc, Originals/SFX/Audio.wav, PSARC.Tests/test_p.psarc, RIFF/WAVE, Rocksmith2014.Audio/Wwise/Wwise.fs, Rocksmith2014/dlc/, impl/main, origin/review/plan-v2-…, review/plan-v3, songs/arr/*.xml, src/Rocksmith2014.Audio/Wwise/wwise2019.zip, src/Rocksmith2014.Audio/Wwise/wwise2021.zip, src/Rocksmith2014.Audio/Wwise/wwise2022.zip, src/Rocksmith2014.Audio/Wwise/wwise2023.zip, src/Rocksmith2014.Conversion/, src/Rocksmith2014.Conversion/*.fs, src/Rocksmith2014.DLCProject/res/rsenumerable_root.flat, src/Rocksmith2014.DLCProject/res/rsenumerable_song.flat, src/…, test/*/metadata.yaml
- [5] skipped, bare artefact names: *_p.psarc, .flat, .fsproj, .npz, Attributes.fs, AttributesCreation.fs, BLOCKED.md, BWV0573.wem, BWV0573_wave.wav, BWV0573_wwise.wem, FROZEN_MANIFEST.sha256, GENERATOR.md, LufsMeter.fs, MANIFEST.md, Midi.fs, ORACLE_MANIFEST.sha256, PATCHES.md, SECURITY.md, SoundBank.fs, THIRD_PARTY.md, VENDORED.md, Volume.fs, Wwise.fs, WwiseFinder.fs, _p.psarc, annotation.zip, arr_bass_RS2.xml, arr_lead_RS2.xml, arrangement.xml, audio_mono-mic.zip, audio_padded.wav, audit.yml, auto_showlights.xml, benchmark.py, benchmark_checks.py, conftest.py, cover.png, crosscheck.yml, crypto.py, default_tone_bass.json, default_tone_guitar.json, events_raw.json, final_runs.json, global.json, ids.json, instrumental.xml, instrumental_capo.xml, make_fixtures.py, make_oracle_xml.py, make_stub_wem.py, masks.py, model_output.npz, notes.json, notes.mid, packages.lock.json, packed_mac.sng, packed_pc.sng, params.json, partially_compressed_test_p.psarc, pianoroll.png, project.json, project_loader.py, psarc.py, report.json, requirements-*.lock, requirements-bench.lock, requirements-dev.lock, requirements-linux.lock, requirements-mac.lock, requirements-win.lock, rsenumerable_*.flat, rsenumerable_root.flat, rsenumerable_song.flat, sng.py, state.json, volatile_fields.json, wwise20XX.zip
- [6] 15 JSON files parsed
- [6] state.json top-level keys: ['awaiting', 'benchmark', 'coldread', 'env', 'freeze', 'gates', 'oracle', 'phases', 'plan_version', 'premortem', 'research', 'status', 'steps', 'updated_utc', 'wwise']
- [7] 105 risk rows; status values: {'mitigated': 8, 'residual': 7, 'open': 1, 'superseded by D-020': 1, 'mitigated in v3.1 — awaiting independent confirmation': 45, 'mitigated in v3.2 — awaiting independent confirmation': 22, 'mitigated in v3.3 — awaiting independent confirmation': 21}
- [8] agreeing class/exit mentions: 18
- [8] D-007 strict limit: 1 %; D-023 item 15 limit: 0.05; T-032 uses 5 %
- [9] D-023 signatures found: ['bnk.parse', 'sng.compare_sections', 'arrangement.read_fretnotes', 'check_tuning_log', 'cache_key', 'micro_f1', 'provenance.collect', 'params.load', 'struct.pack', 'pipeline.run', 'arrangement.build', 'zlib.decompressobj', 'decompress', 'sanitise', 'uuid4', 'hex.upper', 'BLOCKED']; compared with D-002 table: ['arrangement.build', 'pipeline.run']

## Observations outside the nine checks (not counted)

- pipeline.run: parameter lists identical; return annotation stated in D-023 = (none), D-002 table = Path
- plan/DECISIONS.md title says "v3.2" while PLAN/PROTOCOL/state say plan v3.3 (D-023 amendments are in the same file).
- plan/PLAN.md:331 S-022 writes bnk.write(project, ids); the D-002 table has bnk.write(project, ids: BnkIds, which: "main"|"preview") -> bytes (the which argument is missing in PLAN, not in D-023).
- plan/DECISIONS.md D-007 (line ~189) gives the strict RangeError limit as 1 %, D-023 item 15 as 0.05 (5 %); the 1 % and 5 % values need one authoritative source (counted under check 8 only for T-032).
- premortem/RISK_REGISTER.md row(s) ['R-017'] use status "superseded by D-020", which is outside the PROTOCOL.md status vocabulary; counted as neither open nor closed.
- Check 5 skipped 180 bare artefact names (e.g. report.json, notes.json, BWV0573_wave.wav) and 41 upstream-relative paths (e.g. IntegrationTests/..., src/...): they name outputs or upstream files, not repo paths meant to exist now.
