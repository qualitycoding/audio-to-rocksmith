# Assumptions (A-###)

Intake batch from v1 was never answered by the human; defaults below are adopted and marked.
Items marked **GATE** must be confirmed at G-000 before any implementation step runs.

| ID | Assumption | Status | Consequence |
|---|---|---|---|
| A-001 | Support guitar (6-string) and bass (4-string) via `--instrument {guitar,bass}`. 7-string guitar / 5-string bass out of scope for v1. | default | Two tuning tables, one mapper |
| A-002 | Canonical intermediate is `NoteEvent` JSON (D-002). MIDI written as a side output only. | default (changed from v1) | No string/fret loss |
| A-003 | Runtime packaging is pure Python: vendored 0x0L/rocksmith (MIT) for PSARC/SNG bytes, plus Python ports of Rocksmith2014.NET (MIT) conversion/asset modules. No .NET at runtime. Correctness is checked against reference files generated **once** by running Rocksmith2014.NET on our own XML on a developer machine (A-018, D-020); RSTK not used. | **GATE** (re-decided 2026-12-03) | ~4.9k F# lines to port (C-027, estimate). Oracles are exact for SNG (direct `xmlToSng`) and for package entries of fixed-point XMLs; showlights are compared structurally. If nobody can run .NET, structural mode applies and the exactness claim is withdrawn. G-002 remains the only proof of loadability |
| A-004 | Offline accuracy target: note-onset+pitch F1 ≥ 0.70 on the held-out benchmark (D-012). This is a target, not a frozen expected value. | default | Recorded at G-001 |
| A-005 | End-user runtime review is optional (`--review`), not a development gate. | default (changed from v1) | Tool stays fully automatic by default |
| A-006 | Input is a pre-isolated stem. Source separation (Demucs) is out of scope and not a dependency. | default | Mixed input → garbage out; warned, not blocked |
| A-007 | Target game: Rocksmith 2014 Remastered, PC package (`*_p.psarc`). Mac package and RS+ out of scope. | default | Single platform build |
| A-008 | Tool host OS: Windows 10+, macOS 13+, Linux x86-64. On Linux the Wwise step runs under Wine (upstream behaviour, C-015). | default | Linux CI cannot run Wwise; see D-015 |
| A-009 | Time signature default 4/4; override with `--time-signature N/D`. Tempo from beat tracking; override `--bpm` and `--first-beat`. | default | Odd meters need override |
| A-010 | Wwise (proprietary, Audiokinetic account required) is accepted as the **sole** non-open-source runtime dependency, installed by the user. Supported versions = the ones verified in S-023 (initially 2019/2021/2022/2023, C-015); Wwise 2024+ needs a verified template (R10). Not redistributed. | **GATE** | Violates original "open-source only" constraint unless accepted |
| A-011 | Tuning default E standard (A440); `--tuning` accepts names (`E`, `Eb`, `DropD`, `D`) or six/four MIDI numbers. | default | |
| A-012 | Metadata (artist, title, album, year) via CLI flags with defaults title = filename stem, artist `Unknown`, album `a2rs` (D-028 22); album art optional (a generated placeholder is used). | default | |
| A-013 | Python 3.11 (C-011). | default | Python 3.12+ unsupported until basic-pitch relaxes its tensorflow pin |
| A-014 | Benchmark data (GuitarSet, EGSet12, Slakh2100; all CC BY 4.0) is downloaded by the implementer for evaluation only; never committed or shipped. GuitarSet is in-training for basic-pitch, so it is an upper bound only; EGSet12 is the guitar held-out set (D-012). | default | Licence compliance (C-020, C-021, C-034); small held-out set → wide CI |
| A-015 | Flat DD: every arrangement has exactly one difficulty level; no dynamic difficulty in v1. | **GATE** | Players can't use lower difficulty; porting the DD generator is a v2 candidate |
| A-016 | Node.js 22 is a development/CI-only dependency (T-068 cross-check). Never needed by end users. | default | |
| A-017 | basic-pitch 0.4.0 was trained on ~90 % of GuitarSet (random by track) and on Slakh's train split (C-033). GuitarSet results are an in-training upper bound; EGSet12 (CC BY 4.0) is the guitar held-out set; bass has only synthetic Slakh evidence. | **GATE** (accepted in the G-000 re-decision) | SC-4 for guitar rests on 12 short pieces with a wide CI; bass accuracy is not measured on real instruments |
| A-018 | .NET (an exact .NET 10.0.x SDK, recorded in `tests/oracle/GENERATOR.md`; upstream has no `global.json`) is a **development-only** tool used once in S-005 on a developer machine (or by the human) to generate oracle files. It is never a runtime, wheel, lock or product-CI dependency. | **GATE** (accepted in the G-000 re-decision) | Oracle generation needs a machine that can run .NET; if none exists S-005 is BLOCKED (human) |
| A-019 | Repository licence for a2rs's own code: Apache-2.0 (as on the v2 branch). Vendored/ported code keeps its MIT notices (D-022). | default | Human may change at G-000 |
| A-020 | Wwise hosts (Windows primary, optionally macOS and Linux+Wine) and a real stem for G-002 are provided by the human; the implementing agent has none. | default | S-023 is verified with a fake console; real-host results arrive at G-002 |
| A-021 | Assets copied from the MIT-licensed Rocksmith2014.NET repo (`rsenumerable_*.flat`, `wwise20XX.zip` incl. Audiokinetic factory `.wwu`, BWV0573 audio) are redistributed under that repo's MIT notice and listed in THIRD_PARTY.md; provenance of the BWV0573 recording and of the factory files is unverified, so they are used for tests/templates only and can be removed. | default (flagged) | Human may veto at G-000; removing them breaks T-069/T-025 and the Wwise templates |
| A-022 | macOS support is best effort on GitHub's current `macos-latest` (arm64); older macOS versions are not tested (retired runner images). | default | |
