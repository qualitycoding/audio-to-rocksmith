# Review log: v1 → v2 → v3

Plan v1 (the pasted "Hardened TDD" output) was reviewed on 2026-09-23. This file records
what was wrong and where each fix lives, so a reader can audit the revision.

| # | Finding in v1 | Severity | Fix in v2 | Where |
|---|---|---|---|---|
| F1 | Integrity violations: "GitHub access verified" with a literal `<repo-url>`; claims marked "verified" with no spikes; setup "recorded as succeeded" without running | Critical | All claims re-graded from committed evidence only; three real spikes committed with outputs | research/claims.json, research/spikes/ |
| F2 | Toolchain wrong/stale: RSTK "v2.5.0.0", Wwise 2021.1 pairing, Windows-only GUI tool used as CLI | Critical | Packaging via Rocksmith2014.NET (MIT, pinned commit) through a thin in-repo .NET console tool `rs-pack` | D-003, S-020..S-023 |
| F3 | Wwise is proprietary; contradicts "open-source only" constraint; Linux needs Wine | High | Explicit exception A-010 requiring human sign-off (G-000); Linux support documented as "Wwise via Wine" | A-010, G-000 |
| F4 | Arrangement content missing: beat map, anchors, phrases/sections, chord templates, hand shapes, DD, tuning, preview, art, manifest | Critical | Full arrangement pipeline S-013..S-019; DD/phrases/checker reused from Rocksmith2014.NET | PLAN.md, D-006..D-009 |
| F5 | Runtime F1 decision rule impossible (no ground truth per song) | Critical | F1 is an offline benchmark (G-001); runtime uses proxies + optional `--review` pause | D-012, D-013, G-001 |
| F6 | Benchmark and metric unspecified | High | GuitarSet player-05 held-out; Slakh2100 bass test split; mir_eval note-onset F1, 50 ms / 50 cents | D-012, T-040..T-043 |
| F7 | Fret mapping heuristic ("> 5 fret span → reassign") not an algorithm | High | Viterbi over (string, fret) states with explicit cost function | D-008, T-010..T-016 |
| F8 | Demucs pinned and load-bearing though separation was out of scope | Medium | Removed; C-010 dropped | A-006 |
| F9 | Pins stale/unsatisfiable (basic-pitch 0.2.6, numpy 1.24.3, py 3.10.12) | High | Python 3.11 + resolved lock from spike S1/S3; setuptools<81 needed | ENVIRONMENT.md |
| F10 | Irrelevant V&V (convergence order, conservation laws, CAS, "64-bit everywhere") | Low | Replaced with domain checks: synthetic round-trip, determinism, onset tolerance | tests/SPEC.md |
| F11 | Success criteria 2–3 only human-checkable | High | Automated structural verification (unpack, decrypt SNG, compare to XML) before G-002 | S-023, T-060..T-064 |
| F12 | MIDI as intermediate loses string/fret | Medium | Internal NoteEvent JSON is canonical; MIDI emitted as side output | D-002 |
| F13 | Platform ambiguity (host OS vs game platform) | Low | A-008: host = Win/macOS/Linux; target = RS2014 Remastered PC (`_p.psarc`) | A-008 |
| F14 | Development gates conflated with end-user runtime review | Medium | Dev gates G-000..G-002; runtime review is a CLI feature (`--review`) | GATES.md, D-013 |
| F15 | Pre-mortem/cold-read claimed but not run | High | Author pre-mortem round 1 committed and labelled non-independent; independent rounds are S-002 | premortem/ |

New findings surfaced by the v2 spikes (not in v1 at all):
- basic-pitch 0.4.0 **cannot be installed on Python 3.12** on Linux (needs tensorflow<2.15.1; no cp312 wheel). → Python 3.11 (C-011).
- resampy 0.4.2 imports `pkg_resources`, absent from setuptools ≥ 81 → pin `setuptools<81` (C-012).
- Synthetic bass test: basic-pitch emits octave-up false positives (precision 0.667, recall 1.0). → Bass octave-harmonic suppression step (D-007, T-030).
- PSARC TOC uses AES-CFB, SNG uses AES-CTR (v1 said "AES-CTR" for PSARC). (C-001)

## v3 (2026-09-24): remove .NET

Request: achieve the goal without implementing in .NET.

| # | Change | Where |
|---|---|---|
| V3-1 | PSARC/SNG byte layer = vendored 0x0L/rocksmith (MIT), verified bit-exact on real files (S5) and cross-read by psarcjs (S6) | D-003, S-020, T-065, T-068 |
| V3-2 | `tools/rs-pack` (.NET 10 F#) deleted; replaced by Python ports of Rocksmith2014.NET modules, each with an oracle test from its MIT fixtures | D-010, D-016, D-019, S-021..S-024, T-066, T-067, T-069, T-073, T-074 |
| V3-3 | Arrangement XML kept as canonical intermediate (not optional) so the instrumental.xml → instrumental.sng pair can test the converter | D-001, D-016 |
| V3-4 | Phrase generator and DD generator not ported: simple phrases + flat DD (one level) in v1 | D-017, A-015 (G-000) |
| V3-5 | ArrangementChecker replaced by a smaller explicit validator | D-018, T-026 |
| V3-6 | CI WEM fixture = Rocksmith2014.NET's MIT `BWV0573_wwise.wem`; no developer-produced fixture needed | D-015 |
| V3-7 | Volume handled as in the reference (manifest value from BS.1770 loudness), not by normalising audio | D-019, T-069 |
| V3-8 | Steps renumbered: packaging S-020..S-024, then S-030..S-033; G-002 moves to after S-030 | PLAN.md, GATES.md |

What v3 costs compared with v2: ≈3.2k F# lines to port (C-027) instead of calling them; no dynamic difficulty;
a smaller pre-flight validator. What stays: Wwise (no open WEM encoder, C-026).
Fallback if the port stalls: the v2 .NET path (commit 065504c on this branch) is still a valid design.

## v3.1 (2026-12-03): S-002 amendments after the independent review

Reviewers (fresh context): pre-mortem (premortem/round-2-independent.md: 2 Critical, 14 High), cold read (plan/COLD_READ.md: 78 items, 6 blocking), mechanical check (8 failures).
G-000 re-decision: generate oracles once with dev-only .NET; find a clean guitar dataset (EGSet12, spike S11).

| # | Change | Where |
|---|---|---|
| V31-1 | Oracle strategy: reference SNG/BNK/package files generated once by real Rocksmith2014.NET from our own XML (C-029 refuted); T-065 reworded; T-066 injects IDs; T-067/T-073/T-074 compare against `tests/oracle/` | D-020, S-005, T-065..T-077 |
| V31-2 | Guitar held-out = EGSet12 (CC BY 4.0, 12 pieces, 1567 notes) with bootstrap CI; GuitarSet = in-training upper bound; pre-registered `--final` run counter; no burn replacement | D-012, A-017, G-001 |
| V31-3 | Step order: S-004 and S-005 before S-003; S-010 after S-012/13/16; S-030 gated on G-001; T-061/T-063 moved to S-024 | PLAN.md |
| V31-4 | Interfaces and types defined (Tuning, BeatGrid, Issue, Check, VerifyReport, BnkIds, Meta, TranscribeParams, errors); one exit-code table; CLI flags completed (`verify`, `--audio-wem`, `--force`, `--strict`, `--dlc-key`) | D-002, D-011 |
| V31-5 | Arrangement layout: lead-in, COUNT/END rules, anchor width max(4, span+1), default tones copied from fixtures, adaptive strum window, capo semantics, validator codes E001–E013 | D-006a, D-008, D-009, D-009a/b, D-018 |
| V31-6 | Package: DLC key/ID policy, showlights kept, per-instrument expected listings, preview excerpt rules, art handling | D-010, D-010a |
| V31-7 | Wwise: header fix, 600 s timeout, supported-versions rule (R10), human-provided hosts, fake-console tests | D-019, S-023, A-020 |
| V31-8 | Security, licensing, environment: defusedxml, no pickle, entry cap, scoped warning filter (C-039), THIRD_PARTY.md, per-OS locks, macOS backend note | D-021, D-022, D-004, S-004 |
| V31-9 | Self-contained protocol file; branch/commit/checkpoint conventions; BLOCKED.md format | plan/PROTOCOL.md |
| V31-10 | Claims re-graded/added: C-013, C-020, C-027 (≈4.9k lines), C-034..C-039 | research/claims.json |


## v3.2 — response to independent review run 2 (2026-12-03)
Source: premortem/round-4-independent.md (R-201..R-222), plan/COLD_READ.md pass 2 (CR-201..244), plan/MECHANICAL_CHECK.md pass 2 (MC-201..215).

| # | Change | Where |
|---|---|---|
| V32-1 | Oracle design: SNG oracles via `xmlToSng` directly; package oracles only from fixed-point XMLs with GenerateDD/ApplyImprovements/ForcePhraseCreation false; pre-declared volatile fields; 2nd run fresh process ≥ 61 s later; showlights structural; structural fallback mode | D-020, S-005, T-066/T-067/T-073/T-074 |
| V32-2 | S-005 is human-run (sandbox cannot reach .NET SDK/NuGet); exact SDK 10.0.x pinned (no global.json upstream); `.gitattributes`; fixtures via `git archive` | S-005, A-018, ENVIRONMENT |
| V32-3 | Lead-in redesigned (whole-bar padding, grid re-extended backwards); `pipeline.apply_lead_in`; BWV0573 handled via padding or `--drop-early-notes` | D-006a, S-018, S-030, T-025 |
| V32-4 | New step S-025 (post-XML glue); interfaces `check(xml, max_fret, capo, dlc_key)`; anchor copy rule; `--max-fret` default 22; ids.json persistence | PLAN, D-002, D-009, D-010a |
| V32-5 | Benchmark: default-parameter second row, append-only final log, CI-based rule; EGSet12 provenance caveat; CI runner labels; claims C-040, C-041; state.json schema | D-012, C-034, PROTOCOL |

Status: author-applied; risk rows say "mitigated in v3.2 — awaiting independent confirmation" until run 3 confirms.

## v3.3 — response to independent review run 3 (2026-12-04)
Source: premortem/round-6-independent.md (R-301..R-321: 0 Critical, 6 High), plan/COLD_READ_PASS3.md (CR-301..333), plan/MECHANICAL_CHECK_PASS3.md (MC-301..371). All clarifications are collected in D-023 (which wins over earlier text).

| # | Change | Where |
|---|---|---|
| V33-1 | Oracle contract: graph GUIDs volatile, `fix_ms`, normalised package XML, per-case ids/project, harness .fsproj | D-020, D-023 6-10 |
| V33-2 | Frozen helpers in `tests/helpers/`; extra stubs; fixtures/stub WEM rules; fixture path table | D-023 1-5 |
| V33-3 | Interfaces: ArrangementInput/Meta fields, `RunArgs`, stage names, resume rules, `--events-json`, `clean.run(strict)`, `arrangement.build` typing, length rule | D-002, D-023 7, 12-16 |
| V33-4 | Benchmark/CI/process: schemas, results workflow, tests CI job, T-054 redefined, S-030 failure path, risk-status counting | D-023 26-32, PROTOCOL |
| V33-5 | Bookkeeping: counts (54/57), TRACEABILITY, HANDOFF, state.json schema, reference conventions for the mechanical check | PLAN, SPEC, PROTOCOL |

Status: author-applied; rows say "mitigated in v3.3 — awaiting independent confirmation" until run 4.

## v3.4 — response to independent review run 4 (2026-12-04)
Sources: premortem/round-8-independent.md (R-401..R-419: 0 Critical, 3 High), plan/COLD_READ_PASS4.md (CR-401..440: 9 blocking), plan/MECHANICAL_CHECK_PASS4.md (MC-401..423). Root cause: D-023 overrode older text without editing it. v3.4 edits the stale sentences in place and adds D-024 (wins over D-023); precedence is stated in DECISIONS, HANDOFF and PROTOCOL.

| # | Change | Where |
|---|---|---|
| V34-1 | One strict rule (integer, post-min-duration count); `--events-json` vs `--resume-from` exclusive; T-025/T-032 rewritten | D-024 1-2, SPEC |
| V34-2 | `apply_lead_in` returns events; module map; `ArrangementInput` valid and defined; `lock_sha256` source | D-024 3-5 |
| V34-3 | S-010 after S-018; T-003 exempt from red; T-023, T-069, T-068, T-029, T-067, T-026 made precise | D-024 6-13 |
| V34-4 | Stale step bodies edited (S-003, S-005, S-013, S-017, S-024, S-030, S-032); path table via `PATHS.md` | PLAN |
| V34-5 | Process: status vocabulary, runtime-dir waiver, run files, state.json, risk rows | PROTOCOL, state.json, RISK_REGISTER |

## v3.6 — response to independent review run 6 (2026-12-04)
Sources: premortem/round-12-independent.md (R-601..R-613: 0 Critical, 2 High), plan/COLD_READ_PASS6.md (CR-601..621: 8 major), plan/MECHANICAL_CHECK_PASS6.md (MC-601..618). All clarifications are in D-026 (wins over D-025).

| # | Change | Where |
|---|---|---|
| V36-1 | T-023: fixture contract and an S14 procedure that yields an upper bound with a 0.10 margin | D-026 1 |
| V36-2 | NFR-6 check, `--resume-from xml` non-destructive, `--review` for pipeline tests, T-075a/b | D-026 2-5 |
| V36-3 | S-005/S-003 records and hashed copies; verify checks; FROZEN header scope; T-077 hash helper; T-068 contract; tone/appid/toolkit functions | D-026 6-14 |
| V36-4 | Bookkeeping: run counts and files, Outputs lists, SCHEMAS, counts 58, claims C-019, risk rows | PLAN, PROTOCOL, state.json, RISK_REGISTER |

## v3.7 — response to independent review run 7 (2026-12-04)
Sources: premortem/round-14-independent.md (R-701..R-709: 0 Critical, 1 High), plan/COLD_READ_PASS7.md (CR-701..722), plan/MECHANICAL_CHECK_PASS7.md (MC-701..709). All clarifications are in D-027 (wins over D-026).

| # | Change | Where |
|---|---|---|
| V37-1 | Register reconciled from the reports; R-001/R-003 flagged for a human decision | D-027 1 |
| V37-2 | CI failing-dotnet shim, bench-lock constraint | D-027 2 |
| V37-3 | check.js contract; `parse_arrangement`; frozen-set definition; T-078 exit codes | D-027 3, 4, 8, 9 |
| V37-4 | Stale text edited in place; counts; schemas; defaults; oracle paths; T-070/T-023 fixtures | D-027 5-24 |

## v3.8 — response to independent review run 8 and the human's decisions (2026-12-05)
Sources: premortem/round-16-independent.md (R-801..R-811: 0 Critical, 1 High), plan/COLD_READ_PASS8.md (CR-801..824), plan/MECHANICAL_CHECK_PASS8.md (MC-801..810), DEV-014. All clarifications are in D-028 (wins over D-027).

| # | Change | Where |
|---|---|---|
| V38-1 | Oracles generated in GitHub CI; third-party assets fetched, never committed; Apache-2.0; Wwise host timing; v2 branch retired | D-028 1-5 |
| V38-2 | Register completed; status vocabulary extended | D-028 6 |
| V38-3 | Step texts, check.js dry-run, structural mode, frozen set, CI, T-078, ParsedXml, fixtures, stale text | D-028 7-25 |
