# Mechanical reference check - pass 3 (S-002, run 3)

Run 2026-12-03 by a scripted check (`/tmp/mc3/mc_pass3.py`), not by a fresh-context agent. Snapshot: commit `f141b9d` on `review/plan-v3`, clean working tree at run time. Because it is scripted, it does not count as an independent reviewer run under plan/PROTOCOL.md.

Scripts: `/tmp/mc3/mc_pass3.py` (checks, writes `/tmp/mc3/findings.json` and this file). Console log: `/tmp/mc3/run.txt`. Scope: plan/*.md (including COLD_READ_PASS3.md, REVIEW.md, GATE_LOG.md, and the earlier MECHANICAL_CHECK.md logs), tests/SPEC.md, HANDOFF.md, DEVIATIONS.md, premortem/*.md, research/*.md and spike READMEs for ID references; plan/*.md, tests/SPEC.md and HANDOFF.md for paths.

A finding is one failing reference. A range such as `T-001..T-078` is one finding that lists every undefined member.

**Total failures: 71**

## Failures

MC-301. [1] plan/COLD_READ.md:148 `T-072`: T-072 is not defined (SPEC/plan defines only the lettered variants T-072a, T-072b).
MC-302. [1] plan/COLD_READ.md:276 `T-053`: T-053 is not defined (SPEC/plan defines only the lettered variants T-053a, T-053b, T-053c).
MC-303. [1] plan/COLD_READ.md:409 `T-072`: T-072 is not defined (SPEC/plan defines only the lettered variants T-072a, T-072b).
MC-304. [1] plan/COLD_READ.md:426 `T-053`: T-053 is not defined (SPEC/plan defines only the lettered variants T-053a, T-053b, T-053c).
MC-305. [1] plan/COLD_READ.md:427 `T-072`: T-072 is not defined (SPEC/plan defines only the lettered variants T-072a, T-072b).
MC-306. [1] plan/COLD_READ.md:432 `T-072`: T-072 is not defined (SPEC/plan defines only the lettered variants T-072a, T-072b).
MC-307. [1] plan/COLD_READ.md:575 `T-053`: T-053 is not defined (SPEC/plan defines only the lettered variants T-053a, T-053b, T-053c).
MC-308. [1] plan/COLD_READ.md:575 `T-072`: T-072 is not defined (SPEC/plan defines only the lettered variants T-072a, T-072b).
MC-309. [1] plan/COLD_READ_PASS3.md:17 `T-001..T-077`: range expands to undefined T IDs: T-004, T-005, T-006, T-007, T-008, T-009, T-033, T-034, T-035, T-036, T-037, T-038, T-039, T-044, T-045, T-046, T-047, T-048, T-049, T-053, T-055, T-056, T-057, T-058, T-059, T-072.
MC-310. [1] plan/COLD_READ_PASS3.md:19 `T-001..T-078`: range expands to undefined T IDs: T-004, T-005, T-006, T-007, T-008, T-009, T-033, T-034, T-035, T-036, T-037, T-038, T-039, T-044, T-045, T-046, T-047, T-048, T-049, T-053, T-055, T-056, T-057, T-058, T-059, T-072.
MC-311. [1] plan/COLD_READ_PASS3.md:55 `T-001..T-078`: range expands to undefined T IDs: T-004, T-005, T-006, T-007, T-008, T-009, T-033, T-034, T-035, T-036, T-037, T-038, T-039, T-044, T-045, T-046, T-047, T-048, T-049, T-053, T-055, T-056, T-057, T-058, T-059, T-072.
MC-312. [1] plan/DECISIONS.md:402 `T-053`: T-053 is not defined (SPEC/plan defines only the lettered variants T-053a, T-053b, T-053c).
MC-313. [1] plan/MECHANICAL_CHECK.md:33 `T-001..T-077`: range expands to undefined T IDs: T-004, T-005, T-006, T-007, T-008, T-009, T-033, T-034, T-035, T-036, T-037, T-038, T-039, T-044, T-045, T-046, T-047, T-048, T-049, T-053, T-055, T-056, T-057, T-058, T-059, T-072.
MC-314. [1] plan/MECHANICAL_CHECK.md:33 `T-004..T-009`: range expands to undefined T IDs: T-004, T-005, T-006, T-007, T-008, T-009.
MC-315. [1] plan/MECHANICAL_CHECK.md:33 `T-033..T-039`: range expands to undefined T IDs: T-033, T-034, T-035, T-036, T-037, T-038, T-039.
MC-316. [1] plan/MECHANICAL_CHECK.md:33 `T-044..T-049`: range expands to undefined T IDs: T-044, T-045, T-046, T-047, T-048, T-049.
MC-317. [1] plan/MECHANICAL_CHECK.md:33 `T-055..T-059`: range expands to undefined T IDs: T-055, T-056, T-057, T-058, T-059.
MC-318. [1] plan/PLAN.md:139 `T-001..T-078`: range expands to undefined T IDs: T-004, T-005, T-006, T-007, T-008, T-009, T-033, T-034, T-035, T-036, T-037, T-038, T-039, T-044, T-045, T-046, T-047, T-048, T-049, T-053, T-055, T-056, T-057, T-058, T-059, T-072.
MC-319. [1] plan/REVIEW.md:56 `T-065..T-077`: range expands to undefined T IDs: T-072.
MC-320. [1] plan/TRACEABILITY.md:12 `T-072`: T-072 is not defined (SPEC/plan defines only the lettered variants T-072a, T-072b).
MC-321. [1] plan/TRACEABILITY.md:13 `T-053`: T-053 is not defined (SPEC/plan defines only the lettered variants T-053a, T-053b, T-053c).
MC-322. [1] plan/TRACEABILITY.md:19 `T-001..T-077`: range expands to undefined T IDs: T-004, T-005, T-006, T-007, T-008, T-009, T-033, T-034, T-035, T-036, T-037, T-038, T-039, T-044, T-045, T-046, T-047, T-048, T-049, T-053, T-055, T-056, T-057, T-058, T-059, T-072.
MC-323. [1] premortem/RISK_REGISTER.md:5 `T-065..T-077`: range expands to undefined T IDs: T-072.
MC-324. [1] premortem/RISK_REGISTER.md:34 `T-053`: T-053 is not defined (SPEC/plan defines only the lettered variants T-053a, T-053b, T-053c).
MC-325. [1] premortem/RISK_REGISTER.md:54 `T-053`: T-053 is not defined (SPEC/plan defines only the lettered variants T-053a, T-053b, T-053c).
MC-326. [1] premortem/RISK_REGISTER.md:60 `T-067a`: T-067a is not defined.
MC-327. [1] premortem/RISK_REGISTER.md:86 `T-053`: T-053 is not defined (SPEC/plan defines only the lettered variants T-053a, T-053b, T-053c).
MC-328. [1] premortem/round-1.md:26 `T-053`: T-053 is not defined (SPEC/plan defines only the lettered variants T-053a, T-053b, T-053c).
MC-329. [1] premortem/round-2-independent.md:87 `T-053`: T-053 is not defined (SPEC/plan defines only the lettered variants T-053a, T-053b, T-053c).
MC-330. [1] premortem/round-2-independent.md:127 `T-067a`: T-067a is not defined.
MC-331. [1] premortem/round-2-independent.md:128 `T-067b`: T-067b is not defined.
MC-332. [1] premortem/round-2-independent.md:178 `T-053`: T-053 is not defined (SPEC/plan defines only the lettered variants T-053a, T-053b, T-053c).
MC-333. [1] premortem/round-2-independent.md:273 `T-053`: T-053 is not defined (SPEC/plan defines only the lettered variants T-053a, T-053b, T-053c).
MC-334. [1] premortem/round-2-independent.md:312 `T-067a`: T-067a is not defined.
MC-335. [1] premortem/round-4-independent.md:73 `T-053`: T-053 is not defined (SPEC/plan defines only the lettered variants T-053a, T-053b, T-053c).
MC-336. [1] premortem/round-4-independent.md:107 `T-053`: T-053 is not defined (SPEC/plan defines only the lettered variants T-053a, T-053b, T-053c).
MC-337. [2] HANDOFF.md:16 `S-000..S-033`: range expands to undefined S IDs: S-006, S-007, S-008, S-009, S-015, S-026, S-027, S-028, S-029 -- includes gap IDs.
MC-338. [2] plan/COLD_READ.md:47 `S-009`: S-009 is not defined (gap ID: PROTOCOL.md says the gap IDs are reserved and never defined).
MC-339. [2] plan/COLD_READ.md:47 `S-015`: S-015 is not defined (gap ID: PROTOCOL.md says the gap IDs are reserved and never defined).
MC-340. [2] plan/COLD_READ.md:47 `S-029`: S-029 is not defined (gap ID: PROTOCOL.md says the gap IDs are reserved and never defined).
MC-341. [2] plan/MECHANICAL_CHECK.md:35 `S-005..S-009`: range expands to undefined S IDs: S-006, S-007, S-008, S-009 -- includes gap IDs.
MC-342. [2] plan/MECHANICAL_CHECK.md:35 `S-006`: S-006 is not defined (gap ID: PROTOCOL.md says the gap IDs are reserved and never defined).
MC-343. [2] plan/PROTOCOL.md:27 `S-006..S-009`: range expands to undefined S IDs: S-006, S-007, S-008, S-009 -- includes gap IDs.
MC-344. [2] plan/PROTOCOL.md:27 `S-015`: S-015 is not defined (gap ID: PROTOCOL.md says the gap IDs are reserved and never defined).
MC-345. [2] plan/PROTOCOL.md:27 `S-026..S-029`: range expands to undefined S IDs: S-026, S-027, S-028, S-029 -- includes gap IDs.
MC-346. [2] plan/REVIEW.md:11 `S-013..S-019`: range expands to undefined S IDs: S-015 -- includes gap IDs.
MC-347. [2] plan/TRACEABILITY.md:7 `S-011..S-024`: range expands to undefined S IDs: S-015 -- includes gap IDs.
MC-348. [2] premortem/round-2-independent.md:133 `D-016a`: D-016a is not defined.
MC-349. [3] .checkpoints/state.json:9 `phases.2: tests specified (53)`: SPEC defines 57 test IDs.
MC-350. [3] plan/COLD_READ.md:290 `7 blocking`: the count line first says 7 blocking and then corrects it to 6; pass 1 has 6 [blocking] headers.
MC-351. [3] plan/PLAN.md:10 `operational/security/perf 11`: SPEC has 12 operational/security/perf tests (section table rows), prose says 11.
MC-352. [3] plan/PLAN.md:10 `package/oracle 16`: SPEC has 15 package/oracle tests (section table rows), prose says 16.
MC-353. [3] plan/PLAN.md:12 `R-201..R-222`: risk register has 22 rows in the R-200 series (R-201..R-222) that the PLAN header omits.
MC-354. [3] plan/TRACEABILITY.md:19 `T-001..T-077`: range implies a test set ending at T-077; tests/SPEC.md defines 57 test IDs ending at T-078.
MC-355. [5] plan/COLD_READ.md:221 `rocksmith/{crypto,psarc,sng}.py`: path does not exist and no step lists it in Outputs (short form: it resolves only as a2rs/_vendor/rocksmith/crypto.py).
MC-356. [5] plan/COLD_READ.md:389 `res/rsenumerable_*.flat`: path does not exist and no step lists it in Outputs (short form: it resolves only as a2rs/_vendor/res/rsenumerable_*.flat).
MC-357. [5] plan/COLD_READ_PASS3.md:147 `.github/workflows/results.yml`: path does not exist and no step lists it in Outputs.
MC-358. [5] plan/DECISIONS.md:291 `results/final_runs.log`: path does not exist and no step lists it in Outputs.
MC-359. [5] plan/PLAN.md:289 `rocksmith/{crypto,psarc,sng}.py`: path does not exist and no step lists it in Outputs (referenced in S-020) (short form: it resolves only as a2rs/_vendor/rocksmith/crypto.py).
MC-360. [5] plan/SCHEMAS.md:17 `results/final_runs.log`: path does not exist and no step lists it in Outputs.
MC-361. [6] .checkpoints/state.json:2 `awaiting, phases, plan_version, research, status, updated_utc`: top-level keys not in the PROTOCOL.md checkpoint schema.
MC-362. [6] .checkpoints/state.json:40 `steps.S-001`: keys ['deviations', 'done_when', 'outputs'] are not in the schema {status, date, notes}.
MC-363. [6] .checkpoints/state.json:40 `steps.S-001`: status is done but there is no date.
MC-364. [6] .checkpoints/state.json:73 `freeze.hash`: schema key freeze.hash is missing (state.json has {}).
MC-365. [6] .checkpoints/state.json:74 `env.locks`: schema key env.locks is missing (state.json has {}).
MC-366. [6] .checkpoints/state.json:75 `oracle.manifest`: schema key oracle.manifest is missing (state.json has {"mode": "pending"}).
MC-367. [6] .checkpoints/state.json:76 `oracle.mode`: oracle.mode is not a key of the PROTOCOL.md schema (PLAN.md S-005 and DECISIONS.md use oracle.mode).
MC-368. [6] .checkpoints/state.json:78 `benchmark.done`: schema key benchmark.done is missing (state.json has {}).
MC-369. [6] .checkpoints/state.json:79 `wwise.hosts`: schema key wwise.hosts is missing (state.json has {}).
MC-370. [6] .checkpoints/state.json:80 `premortem.rounds`: schema key premortem.rounds is missing (state.json has {"runs": 2}).
MC-371. [6] .checkpoints/state.json:81 `premortem.runs`: premortem.runs is not a key of the PROTOCOL.md schema (schema says premortem.rounds).

## Counts per category

| Cat | Check | Checks run | Failures |
|---|---|---|---|
| 1 | test IDs and SPEC coverage | 843 | 36 |
| 2 | step, decision, assumption, risk, claim, deviation, gate IDs | 2807 | 12 |
| 3 | counts stated in prose | 22 | 6 |
| 4 | step dependencies and order | 53 | 0 |
| 5 | file paths in backticks | 171 | 6 |
| 6 | JSON and checkpoint schema | 34 | 11 |
| 7 | risk register statuses | 84 | 0 |
| 8 | exit codes | 37 | 0 |

## Exemptions and notes (not counted as failures)

- C-010 is a retired claim (research/claims.json dropped list); referenced at REVIEW.md:15 as a retirement note, not counted
- C-010 is a retired claim (research/claims.json dropped list); referenced at claims.json:12 as a retirement note, not counted
- exempt (upstream Rocksmith2014.NET file (absent at b87c9a3, A-018)): global.json at ASSUMPTIONS.md:25
- not a repo path (git ref or extension mention): .wwu at ASSUMPTIONS.md:28
- not a repo path (git ref or extension mention): origin/review/plan-v2-20260923T200925Z at COLD_READ.md:7
- not a repo path (git ref or extension mention): review/plan-v3 at COLD_READ.md:17
- not a repo path (git ref or extension mention): origin/review/plan-v2-20260923T200925Z at COLD_READ.md:17
- not a repo path (git ref or extension mention): origin/s001 at COLD_READ.md:17
- not a repo path (git ref or extension mention): origin/review/plan-v2-…:HANDOFF.md at COLD_READ.md:21
- exempt (v2 branch (DEV-005)): ADDENDUM-PLAN-V3.9.md at COLD_READ.md:22
- exempt (v2 branch (DEV-005)): plan/ADDENDUM-V3.9-GAP.md at COLD_READ.md:22
- exempt (v2 branch (DEV-005)): plan/CI-MATRIX.md at COLD_READ.md:22
- exempt (v2 branch (DEV-005)): EXECUTION_LOG.md at COLD_READ.md:22
- exempt (v2 branch material (DEV-005)): reviews/* at COLD_READ.md:22
- exempt (upstream or runtime path): IntegrationTests/psarc/test_p.psarc at COLD_READ.md:77
- exempt (upstream or runtime path): .../PSARC.Tests/test_p.psarc at COLD_READ.md:77
- not a repo path (git ref or extension mention): .wem at COLD_READ.md:80
- exempt (upstream or runtime path): Rocksmith2014.PSARC.Tests/test_p.psarc at COLD_READ.md:83
- exempt (upstream or runtime path): out/ at COLD_READ.md:265
- not a repo path (git ref or extension mention): .gitignore at COLD_READ.md:265
- not a repo path (git ref or extension mention): review/plan-v3 at COLD_READ.md:303
- not a repo path (git ref or extension mention): impl/main at COLD_READ.md:333
- not a repo path (git ref or extension mention): .psarc at COLD_READ.md:343
- not a repo path (git ref or extension mention): .wem at COLD_READ.md:343
- not a repo path (git ref or extension mention): .ogg at COLD_READ.md:343
- not a repo path (git ref or extension mention): .wav at COLD_READ.md:343
- not a repo path (git ref or extension mention): .flac at COLD_READ.md:343
- not a repo path (git ref or extension mention): .wwu at COLD_READ.md:348
- exempt (upstream Rocksmith2014.NET file (absent at b87c9a3, A-018)): global.json at COLD_READ.md:383
- exempt (upstream Rocksmith2014.NET file (absent at b87c9a3, A-018)): global.json at COLD_READ.md:383
- exempt (upstream Rocksmith2014.NET file (absent at b87c9a3, A-018)): global.json at COLD_READ.md:383
- exempt (upstream or runtime path): IntegrationTests/psarc/test_p.psarc at COLD_READ.md:387
- exempt (upstream or runtime path): Audio.Tests/ at COLD_READ.md:388
- exempt (upstream or runtime path): Rocksmith2014.Audio.Tests/ at COLD_READ.md:388
- exempt (upstream or runtime path): src/Rocksmith2014.DLCProject/res/ at COLD_READ.md:389
- exempt (upstream or runtime path): src/Rocksmith2014.Audio/Wwise/ at COLD_READ.md:390
- exempt (upstream or runtime path): Rocksmith2014.DLCProject.Tests/ at COLD_READ.md:391
- exempt (upstream or runtime path): src/ at COLD_READ.md:393
- exempt (upstream or runtime path): src/ at COLD_READ.md:393
- not a repo path (git ref or extension mention): .psarc at COLD_READ.md:513
- exempt (upstream or runtime path): Audio/Volume/*.fs at COLD_READ.md:530
- not a repo path (git ref or extension mention): review/plan-v3 at COLD_READ_PASS3.md:3
- exempt (upstream or runtime path): out/fixtures/ at COLD_READ_PASS3.md:34
- not a path (no file or directory name): Song.parse/Song.build at COLD_READ_PASS3.md:40
- not a repo path (git ref or extension mention): tests/… at COLD_READ_PASS3.md:68
- not a repo path (git ref or extension mention): src/… at COLD_READ_PASS3.md:68
- exempt (upstream or runtime path): PSARC.Tests/test_p.psarc at COLD_READ_PASS3.md:68
- exempt (upstream or runtime path): IntegrationTests/project/... at COLD_READ_PASS3.md:68
- exempt (upstream or runtime path): src/Rocksmith2014.Audio/Wwise/ at COLD_READ_PASS3.md:69
- exempt (upstream or runtime path): Rocksmith2014.Conversion.Tests/instrumental.xml at COLD_READ_PASS3.md:70
- not a repo path (git ref or extension mention): .npz at DECISIONS.md:91
- not a path (no file or directory name): ./out at DECISIONS.md:112
- exempt (upstream or runtime path): test/*/metadata.yaml at DECISIONS.md:299
- exempt (upstream or runtime path): work/bench/ at DECISIONS.md:311
- exempt (upstream or runtime path): src/Rocksmith2014.Conversion/ at DECISIONS.md:342
- exempt (upstream or runtime path): Rocksmith2014.Audio/Wwise/Wwise.fs at DECISIONS.md:365
- exempt (upstream or runtime path): Originals/SFX/Audio.wav at DECISIONS.md:368
- exempt (upstream or runtime path): .cache/Windows/SFX at DECISIONS.md:370
- not a path (no file or directory name): RIFF/WAVE at DECISIONS.md:370
- not a repo path (git ref or extension mention): .wwu at DECISIONS.md:375
- exempt (upstream runtime cache): auto_showlights.xml at DECISIONS.md:388
- exempt (upstream Rocksmith2014.NET file (absent at b87c9a3, A-018)): global.json at DECISIONS.md:390
- exempt (upstream or runtime path): PSARC.Tests/test_p.psarc at DECISIONS.md:396
- not a repo path (git ref or extension mention): .wwu at DECISIONS.md:409
- exempt (upstream Rocksmith2014.NET file (absent at b87c9a3, A-018)): global.json at ENVIRONMENT.md:22
- exempt (upstream or runtime path): Rocksmith2014/dlc/ at GATES.md:7
- exempt (upstream or runtime path): test/*/metadata.yaml at MECHANICAL_CHECK.md:16
- exempt (upstream or runtime path): out/ at MECHANICAL_CHECK.md:16
- exempt (upstream or runtime path): work/ at MECHANICAL_CHECK.md:16
- exempt (upstream or runtime path): .venv/ at MECHANICAL_CHECK.md:16
- exempt (upstream or runtime path): 0x0L/rocksmith at MECHANICAL_CHECK.md:16
- exempt (upstream or runtime path): src/Rocksmith2014.Conversion/*.fs at MECHANICAL_CHECK.md:16
- exempt (upstream or runtime path): Rocksmith2014.Audio/Wwise/Wwise.fs at MECHANICAL_CHECK.md:16
- exempt (upstream or runtime path): Rocksmith2014.Conversion.Tests/instrumental.xml at MECHANICAL_CHECK.md:16
- exempt (upstream or runtime path): IntegrationTests/psarc/test_p.psarc at MECHANICAL_CHECK.md:16
- exempt (upstream or runtime path): DLCProject/* at MECHANICAL_CHECK.md:16
- exempt (upstream or runtime path): Manifest/AttributesCreation.fs at MECHANICAL_CHECK.md:16
- exempt (upstream or runtime path): AggregateGraph/*.fs at MECHANICAL_CHECK.md:16
- exempt (upstream or runtime path): Audio/Volume/*.fs at MECHANICAL_CHECK.md:16
- exempt (upstream or runtime path): audio/windows/song_integrationtest.bnk at MECHANICAL_CHECK.md:16
- exempt (upstream or runtime path): gamexblocks/nsongs/integrationtest.xblock at MECHANICAL_CHECK.md:16
- exempt (upstream or runtime path): songs/arr/*.xml at MECHANICAL_CHECK.md:16
- exempt (upstream or runtime path): Originals/SFX/Audio.wav at MECHANICAL_CHECK.md:16
- exempt (upstream or runtime path): .cache/Windows/SFX at MECHANICAL_CHECK.md:16
- exempt (Wwise project internal): Template.wproj at MECHANICAL_CHECK.md:16
- exempt (upstream or runtime path): Rocksmith2014/dlc/ at MECHANICAL_CHECK.md:16
- exempt (upstream or runtime path): BLOCKED.md at MECHANICAL_CHECK.md:16
- exempt (deleted historical tool (REVIEW.md)): tools/rs-pack at MECHANICAL_CHECK.md:16
- not a repo path (git ref or extension mention): impl/main at PLAN.md:79
- not a repo path (git ref or extension mention): .gitignore at PLAN.md:92
- exempt (upstream or runtime path): refs/ at PLAN.md:96
- not a repo path (git ref or extension mention): .gitattributes at PLAN.md:99
- exempt (upstream or runtime path): refs/ at PLAN.md:110
- not a repo path (git ref or extension mention): tests/… at PLAN.md:112
- not a repo path (git ref or extension mention): src/… at PLAN.md:112
- exempt (upstream or runtime path): PSARC.Tests/test_p.psarc at PLAN.md:113
- exempt (upstream or runtime path): IntegrationTests/psarc/test_p.psarc at PLAN.md:113
- exempt (upstream or runtime path): IntegrationTests/project/{arr_lead_RS2.xml,arr_bass_RS2.xml,BWV0573.wem,BWV0573_preview.wem,cover.png} at PLAN.md:114
- exempt (upstream or runtime path): Audio.Tests/BWV0573_{wave.wav,wwise.wem,vorbis.ogg,flac.flac} at PLAN.md:114
- exempt (upstream or runtime path): DLCProject.Tests/test.bnk at PLAN.md:114
- exempt (upstream or runtime path): src/Rocksmith2014.DLCProject/res/rsenumerable_{root,song}.flat at PLAN.md:114
- exempt (upstream or runtime path): src/Rocksmith2014.Audio/Wwise/wwise20{19,21,22,23}.zip at PLAN.md:115
- not a repo path (git ref or extension mention): .npz at PLAN.md:168
- exempt (upstream or runtime path): refs/ at PLAN.md:287
- exempt (upstream or runtime path): src/Rocksmith2014.Conversion/*.fs at PLAN.md:304
- exempt (upstream or runtime path): refs/ at PLAN.md:304
- exempt (upstream or runtime path): out/README-G002.txt at PLAN.md:392
- exempt (upstream or runtime path): out/fixtures/ at PLAN.md:392
- exempt (upstream or runtime path): out/ at PLAN.md:393
- not a repo path (git ref or extension mention): impl/main at PLAN.md:434
- exempt (upstream or runtime path): BLOCKED.md at PROTOCOL.md:8
- not a repo path (git ref or extension mention): review/plan-v3 at PROTOCOL.md:20
- not a repo path (git ref or extension mention): impl/main at PROTOCOL.md:20
- not a repo path (git ref or extension mention): impl/main at PROTOCOL.md:22
- not a repo path (git ref or extension mention): origin/review/plan-v2-… at PROTOCOL.md:22
- exempt (upstream or runtime path): refs/ at PROTOCOL.md:28
- exempt (upstream or runtime path): out/ at PROTOCOL.md:31
- exempt (upstream or runtime path): out/README-G002.txt at PROTOCOL.md:32
- exempt (upstream or runtime path): Rocksmith2014/dlc/ at PROTOCOL.md:32
- exempt (deleted historical tool (REVIEW.md)): tools/rs-pack at REVIEW.md:37
- not a repo path (git ref or extension mention): .gitattributes at REVIEW.md:74
- not a path (no file or directory name): RIFF/WAVE at SPEC.md:65
- not a repo path (git ref or extension mention): .npz at SPEC.md:75
- not a repo path (git ref or extension mention): review/plan-v3 at HANDOFF.md:3
- state.json gates.G-001 is null (not yet decided; not counted)
- state.json gates.G-002 is null (not yet decided; not counted)
- D-011 exit table: 12 codes parsed from DECISIONS.md:275
- SPEC 71: exit 11 checked against D-011 (Wwise not found)
- SPEC 71: exit 12 checked against D-011 (Wwise failed/timed out)
- SPEC rows per section: {'unit': 17, 'integration': 9, 'package/oracle': 15, 'operational/security/perf': 12, 'benchmark': 4}; total 57; distinct defined IDs 57
- COLD_READ pass 1 item headers: 78 ({'major': 39, 'minor': 33, 'blocking': 6})
- premortem run 1 table rows for R-101..R-139: critical 2, high 25
- 225 bare file names (no directory part, e.g. `report.json`) were not treated as repo paths; they are run-output or upstream names.

