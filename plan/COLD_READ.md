# Cold read — pass 1 (S-002)

Run 2026-12-03 by a fresh-context Sonnet agent given only this branch. Recorded verbatim.

# Dry-run findings: HANDOFF.md and plan/PLAN.md (S-000 to S-033)

Nothing was executed and nothing in the repo was edited. I searched the repo before reporting each item. Some items are contradictions found by comparing the branch with `origin/review/plan-v2-20260923T200925Z` and with `git log`.

## General / HANDOFF.md

- **CR-001 [major] Start step is contradictory.**
  - `HANDOFF.md`: "Status: READY — G-000 passed 2026-09-24. Start at S-001."
  - `plan/PLAN.md` line 3: "S-001 complete … Next: S-002." `.checkpoints/state.json`: `"awaiting": "S-002"`.
  - Reading A: re-run S-001. Reading B: S-001 is done, so start at S-002.
  - `plan/PLAN.md` lines 11–12 also still lists "research round 3+ (S-001)" under "Still to do".
- **CR-002 [major] Branch and push target are never named.**
  - `HANDOFF.md` has no branch or remote. The checked-out branch is `review/plan-v3`; the remote default is `origin/review/plan-v2-20260923T200925Z`; `origin/s001` also exists.
  - S-033 says "tag … on the generation branch", which is undefined. `.checkpoints/state.json` phase "5": "pushed" is undefined.
  - There is no commit cadence, message format or push instruction. Do I commit per step, and to which branch?
- **CR-003 [major] A v3.9 addendum exists only on another branch.**
  - `origin/review/plan-v2-…:HANDOFF.md` says "Reading order: HANDOFF.md → ADDENDUM-PLAN-V3.9.md → plan/PLAN.md. Later protocol amendments take precedence only where the gap ledger says so."
  - That branch also holds `ADDENDUM-PLAN-V3.9.md`, `plan/ADDENDUM-V3.9-GAP.md`, `plan/CI-MATRIX.md`, `EXECUTION_LOG.md`, `reviews/*`, `README.md` and `LICENSE` (Apache 2.0 per its git log).
  - None of these are in this tree, and `HANDOFF.md` here does not mention them.
  - Does the addendum bind me? S-032 says "README" and the licence terms are never stated here.
- **CR-004 [major] "Tier" is undefined.** Steps carry "Tier: Opus / Sonnet / Haiku / Fable (Mythos)".
  - Reading A: the step must be run by that model. Reading B: a hint for sub-agent choice.
  - "Fable (Mythos)" appears nowhere else in the repo.
  - I do not know whether I must switch models or spawn agents.
- **CR-005 [major] The planning protocol the plan relies on is not in the repo.** Undefined terms:
  - "Phase 4" (`plan/PLAN.md` S-002), "Phase 0–5" (`.checkpoints/state.json` only as labels), "protocol max 6" (`research/rounds/round-3.md`), "Test Challenge Rule" (`plan/DECISIONS.md` R8, `plan/PLAN.md` S-003).
  - Memory hint: these probably live in the user's planning protocol (qualitycoding/skills repo). That is not this repo.
- **CR-006 [major] No human channel and no BLOCKED.md format.**
  - `HANDOFF.md`: "Halt and write BLOCKED.md". Nothing says where it goes, what it contains, whether to stop all work or only dependent steps, or how the human is told or answers.
  - Only G-000 shows a chat exchange (`plan/GATE_LOG.md`).
  - Gates G-001 and G-002 and every "escalate" or "human decision" (D-015, R7, S-002 non-convergence) depend on this.
- **CR-007 [major] No credentials are specified anywhere.**
  - Needed for: `git push`; GitHub Actions on ubuntu, windows and macos (S-003 `freeze.yml`, S-004 `ci.yml`, S-024 `crosscheck.yml`); a Windows host with Wwise (Audiokinetic account, S-023); a macOS host and a Linux+Wine host (S-023).
  - `premortem/RISK_REGISTER.md` R-010 says "Plaintext GitHub token pasted in chat… Revoke token; use a fine-grained, repo-scoped, short-expiry token — open (human)". No replacement token or auth method is given.
- **CR-008 [minor] `.checkpoints/state.json` format is under-specified.**
  - Checkpoint keys in `plan/PLAN.md` (`gates.G-000 = answer`, `step.S-011`, `freeze.hash`, `env.locks`, `wwise.hosts`, `benchmark.done`, `premortem.rounds`, `coldread.passes`) do not match the file.
  - The file has `steps.S-000` as a string, `steps.S-001` as an object, and no `freeze`, `env`, `wwise`, `benchmark`, `premortem` or `coldread` keys.
  - Are `step.S-011` and `steps.S-011` the same? What is the value shape ("answer" versus `{decision, date, record}`)?
- **CR-009 [minor] Interface changes versus the "public interface" halt rule.**
  - `HANDOFF.md` halts for anything touching "a public interface".
  - Several steps require adding things D-011 does not list (see CR-031, CR-032). The boundary of "touching" is undefined.
  - The Default rule ("most reversible option") gives no tie-break.
- **CR-010 [minor] Step numbering has gaps.** There is no S-005 to S-009, S-015 or S-025 to S-029, and no statement that this is intentional.
- **CR-011 [minor] A reference-source checkout is never specified.**
  - Many steps say "read Rocksmith2014.NET @ b87c9a3" and "0x0L/rocksmith @ d21b70b". `research/SOURCES.md` gives the sources, but no step says where to clone them, in what directory, or that network access is needed.

## S-000 (already done)

- **CR-012 [minor] Checkpoint shape differs.** `gates.G-000` is "answer" in the step but a `{decision,date,record}` object in `.checkpoints/state.json`.

## S-001 (already done; checked for consistency)

- **CR-013 [minor] "Done when" is stale.**
  - `plan/PLAN.md`: "No load-bearing claim below corroborated except C-017 and C-028". `research/claims.json` now has C-017 as refuted, replaced by C-031.
  - C-007 is load-bearing and corroborated, with `evidence: None`. Its note says "to be cited precisely in S-001", but no citation was added.
- **CR-014 [minor] Action 4 deviated.** DEV-001: the adversarial pass was run by the author instead of a fresh Opus agent. Whether S-001 counts as "done" for later steps is not stated; DEV-001 only says S-002 must re-examine C-030, C-031, T-066, T-073 and T-074.

## S-002

- **CR-015 [blocking] Fresh agents may be impossible.**
  - The step needs a fresh Opus agent, a fresh Sonnet agent and a Haiku agent. DEV-001 shows a session may be unable to spawn them.
  - Reading A: do it myself and log a DEV, as the author did. Reading B: halt with BLOCKED because independence is the point.
  - The Default rule says to halt on "integrity" matters, but it is not stated whether independence counts.
- **CR-016 [major] "starting from premortem/round-1.md" is ambiguous.** Reading A: redo round 1. Reading B: continue from round 2. The "max 5" is also unclear: does it include the author's round 1 and 1b?
- **CR-017 [major] `plan/COLD_READ.md` has no format.** It does not exist, and there is no schema, no definition of an "item", no severity use, and no rule for who answers questions that need the human (this dry run is exactly that).
- **CR-018 [minor] "0 open Critical/High" is undefined for status values.** Statuses used are `mitigated`, `residual` and `open (human)`. R-010 is open but Low. Does residual count as open?

## S-003

- **CR-019 [blocking] The oracle fixture list is incomplete.**
  - `research/spikes/S5-pyrocksmith-real-fixtures/oracle_fixture_sha256.txt` has 7 files.
  - Missing but required:
    - `IntegrationTests/psarc/test_p.psarc` (T-066 "song_integrationtest.bnk", T-073 xblock, T-074 manifest/HSAN, T-061). It has no SHA anywhere. `.../PSARC.Tests/test_p.psarc` (sha `dea18f52…`) is a different file with the same name.
    - `packed_pc.sng` and `packed_mac.sng` (T-065 names "unpacked, packed_pc, packed_mac, instrumental").
    - `partially_compressed_test_p.psarc` ("every oracle PSARC", T-065; S5 `result.json`).
    - The BWV0573 audio for T-069 ("BWV0573 fixture audio"). Only the `.wem` is listed. Which audio file is meant (WAV, or `BWV0573_vorbis.ogg` inside the PSARC)?
  - "`sha256sum -c` against the S5 list must pass" cannot cover them.
- **CR-020 [major] Destination layout and name collision.**
  - Hash-list paths are like `Rocksmith2014.PSARC.Tests/test_p.psarc`. Tests reference flat paths: `tests/fixtures/rsnet/instrumental.xml`, `tests/fixtures/rsnet/BWV0573_wwise.wem`.
  - Flat copying would collide the two `test_p.psarc` files. No target names are given.
- **CR-021 [blocking] Dev dependencies are installed after they are needed.**
  - S-003 writes and runs pytest, hypothesis (T-003) and lxml (T-020).
  - Per `plan/ENVIRONMENT.md` and S-004, `requirements-dev.lock` is created in S-004, which depends on S-003. `requirements.lock` has none of them (I grepped).
  - There is also no `pyproject.toml` or `setup` for the `a2rs` package (see CR-025).
- **CR-022 [major] S-003 action 4 is self-contradictory.** "every test fails (NotImplementedError / ImportError of the vendored module), zero collection errors". A module-level ImportError is a collection error. Reading A: imports inside test bodies. Reading B: a stub package `a2rs/_vendor/rocksmith` that raises.
- **CR-023 [major] Several frozen tests need decisions the spec does not make.** The author of the frozen tests must invent these:
  - T-026: "rejected with that rule's code". D-018 lists errors in prose with no codes, and `Issue` is undefined.
  - T-013 compares "Viterbi total cost" to greedy cost, but no cost function or total is in the D-002 interface list.
  - T-024 "identical job JSON": "job JSON" is undefined.
  - T-002 "exit code 2 path" for `audio.load`, a function returning a tuple. The exception types are undefined.
  - T-018 "exit 3" from `beats.grid`, again an exception type.
  - T-051 "Kill during transcription": the kill mechanism is unspecified.
  - T-016 expects "E1 A1 D2 G2", but the tuning type is never defined.
- **CR-024 [minor] Tests versus the "no network" convention.**
  - `tests/SPEC.md`: "no network". T-054 (`pip-audit`) needs it. T-040..T-043 need datasets that "never committed", so they cannot pass without them.
  - Generated fixtures: are they committed? They are "hashed". Cross-OS float determinism of synthetic audio is not addressed, yet the manifest check runs in CI.
  - Which OS runs `freeze.yml`? "FROZEN headers" have no format.
- **CR-025 [major] Packaging metadata is undefined.** No `pyproject.toml`, entry point `a2rs`, or package layout. There is no dependency source for S-004's `uv pip compile` (CR-028).
- **CR-026 [major] Interface types are undefined.** `BeatGrid`, `Issue`, `VerifyReport`, `meta`, `params` and `weights=DEFAULT` are never defined; `tuning` is only implied as MIDI ints by T-010.
  - `--tuning` names (`E`, `Eb`, `DropD`, `D`) have no MIDI tables for guitar or bass.
  - The `--max-fret 22|24` default is not stated.
  - `--out` and `--work` defaults are not stated, nor how `<song>` and the DLC key are derived. A-012 says only "defaults derived from filename".
- **CR-027 [minor] T-061 name substitution is under-specified.** Expected entries come "minus vocal/lyric entries" from a package with four arrangements. The mapping to a single-arrangement output (Lead or Rhythm or Bass naming) is not defined (see CR-043).

## S-004

- **CR-028 [major] `uv pip compile` has no input file.** `requirements.lock` is a freeze and no `requirements.in` or `pyproject` exists. Which direct dependencies, and at which versions?
- **CR-029 [major] `matplotlib` is placed in the dev lock but needed at runtime.** S-004 puts it in `requirements-dev.lock`, but S-018 and T-024 produce `pianoroll.png` at runtime. S-010 also needs unlisted packages (a JAMS reader, PyYAML for Slakh `metadata.yaml`; neither is in the lock). Version pins for `pyloudnorm` and the dev tools are not given, and compatibility with numpy 1.26.4 and scipy 1.17.1 is unverified.
- **CR-030 [minor] The lock hash goes stale.** `plan/ENVIRONMENT.md` records a lock SHA-256 and D-014 embeds the `requirements.lock` hash. Adding `pyloudnorm` changes it, and the per-OS locks are not addressed.
- **CR-031 [minor] CI runner details are not given.**
  - OS image labels, macOS architecture (arm64 or Intel; A-008 says "macOS 13+") and exact 3.11 patch are missing.
  - `tensorflow-macos` is mentioned only in the failure branch.
  - The failure rule "accept if the import and T-023 pass" conflicts with "Done when: CI import job green" (import only).

## S-010

- **CR-032 [major] Dependencies are incomplete.** S-010 lists `Depends on: S-003, S-011`. It needs `a2rs.transcribe` and `clean` (S-012), `beats` (S-013, for the beat-accuracy metric) and `fretmap` (S-016, for string agreement, T-043).
- **CR-033 [major] Nothing gates later steps on G-001.** No step after S-010 depends on it (S-030 and S-033 do not). R4 says "stop" at F1 < 0.50, but the effect on S-012 onwards is not defined. Do I pause there, or build on?
- **CR-034 [major] The tuning grid is not defined.** "grid ≤ 48 configs" gives no parameters, values, objective (micro-F1?), or tie-break. Which D-005 values are tuned (bass is excluded by D-012)?
  - Bass thresholds: "bass uses the guitar-tuned thresholds with the D-005 bass frequency range" versus D-005's own bass values (`minimum_note_length` 80 ms). Reading A: inherit the tuned guitar thresholds. Reading B: keep the D-005 bass values.
- **CR-035 [major] G-001 `iterate` conflicts with D-012.**
  - `plan/GATES.md`: after the held-out burn, "new held-out = GuitarSet player 04 minus the two mis-timed excerpts (58)".
  - `plan/DECISIONS.md` D-012: the tuning split is players 00–04. Player 04 is already in tuning, so the new held-out overlaps it.
  - Is tuning reduced to 00–03? What happens to bass?
- **CR-036 [major] "10 h budget" has no definition.** It appears in D-012 and S-010's failure rule only. It could be wall-clock or CPU time, on unspecified hardware.
- **CR-037 [major] Slakh handling is under-specified.**
  - The 104.3 GB tarball: free disk, bandwidth, and whether Zenodo allows streaming extraction from a `.tar.gz`. Nothing says what to do if the host cannot reach it. R-016 mentions "BabySlakh" as a fallback, with no source or URL.
  - T-042 "count equals split size": for bass, 151 tracks or the number of bass sources? Mixes may have several bass sources and a track may lack `audio_rendered: true`. Is skipping such a track a "silent skip"?
- **CR-038 [major] Tuning weights: "tuned" versus "report-only".** D-008 says weights are "to be tuned against GuitarSet string labels in S-010, report-only". Does S-010 change `DEFAULT` weights (D-008) or only report agreement? T-013 and T-043 interact.
- **CR-039 [minor] Smaller G-001 gaps.**
  - "5 random held-out piano-rolls per instrument (seeded)": which seed, and what the plot shows (reference, estimate, or both).
  - `a2rs/params.json` and the tuning-log schema are undefined. T-040 checks it, and S-011/S-012 use params before S-010 produces it.
  - R4–R6 thresholds apply "per instrument" with no combined rule.
  - The full citations for Xi 2018 and Manilow 2019 are not recorded. D-012 asks for "DOIs"; only dataset DOIs exist in `research/spikes/S8-datasets/README.md`.

## S-011

- **CR-040 [major] Exit codes conflict.**
  - D-011: "6 packaging failure (message carries codes 10–13)".
  - D-010 and T-050: "Missing Wwise → exit 11", "validation error → exit 10".
  - Does the process exit 6 or 10–13?
  - The `a2rs verify` subcommand (D-001, S-024) conflicts with the positional `STEM` in D-011. Its CLI and exit codes are undefined.
- **CR-041 [major] The CLI synopsis is missing flags that other files require.** D-011 omits `--audio-wem` (D-010, D-015, T-025), `--force` (D-013) and `verify`. This collides with the halt rule on "public interface" (CR-009).
- **CR-042 [major] T-072 cannot go green at S-011.** S-011 lists "Evidence … T-072: provenance fields present in every result file". The result files (`report.json` S-018, `benchmark.json` S-010) do not exist yet. The "vendored pyrocksmith commit" (D-014) is created only in S-020 (VENDORED.md).
- **CR-043 [minor] Input checks are under-specified.**
  - T-002: is the format detected by extension or by magic bytes? "silent" has no threshold. Stereo to mono method is not stated.
  - Where `OMP_NUM_THREADS` and the other env vars from `plan/ENVIRONMENT.md` are set (CLI, before the TF import?) is not stated.

## S-012

- **CR-044 [major] `clean.run(events, instrument)` cannot implement D-007.** D-007 needs the tuning, `--auto-tuning`, the dropped count and exit 4, and "choose the drop/down tuning that fits". The signature has no tuning, flag or return channel, and T-032 tests exactly this. The rule order (merge, min-duration, octave, range) is also unspecified.
- **CR-045 [major] The basic-pitch wrapper is under-specified.**
  - `transcribe.run(audio, sr, …)` takes an array, but `predict` in `research/spikes/S3-basic-pitch-synthetic/run.py` takes a file path. Is a temp WAV expected?
  - `multiple_pitch_bends`, `melodia_trick` and `midi_tempo` are undecided, but `NoteEvent.bend_cents` and the D-009 bends need pitch bends.
  - "cache model_output in the work dir": the format and key are undefined.
  - "Auto-tuning candidates" and their priority are not listed ("the drop/down tuning that fits").

## S-013

- **CR-046 [major] `--bpm` semantics conflict.**
  - A-009: "override `--bpm` and `--first-beat`".
  - D-006: `--bpm` used only if fewer than 8 beats are detected. `--first-beat` appears only for the downbeat.
  - Reading A: `--bpm` always overrides detection. Reading B: only as a fallback.
  - With fewer than 8 beats and no `--first-beat`, where does the constant grid start, and until when?
- **CR-047 [minor] The failure rule is stale.** S-013 failure: "try `librosa.beat.plp`, then a constant-tempo fit". D-006 and S10 already show a constant fit fails at ±2 % drift. "Relevant claims: C-017" points to the refuted claim, not C-031.
- **CR-048 [minor] Smaller D-006 gaps.**
  - Where the "unsteady tempo" warning goes (stderr, `report.json`, or both) is not stated.
  - Non-4/4 beat units (6/8) for ebeats are not defined.
  - A snap tie-break and what "nearest onset" means are not given.

## S-014

- **CR-049 [minor] Clustering rule has two readings.** "onset clustering (30 ms)": consecutive gap ≤ 30 ms (chaining) versus within 30 ms of the cluster's first onset. A chain of three onsets at 0, 25 and 50 ms differs. T-019 passes under both. Whether the boundary is "<" or "≤" 30 ms is also unstated.

## S-016

- **CR-050 [major] D-008 terms are undefined.**
  - `centroid_t` (mean of fretted notes, or all including open?), `string_jumps`, `mean_fret` (open strings included?), and "emission cost" in S-016's cap rule are not defined.
  - Frozen tests T-013 and T-015 constrain the answer.
  - With a capo, is the capo-fret note "open" for the span and `open_count` rules?
- **CR-051 [minor] The state cap makes the DP inexact.** The 2000 cap with "lowest emission cost" can break T-013 optimality. The fallback (10 000, then BLOCKED) is given, but the cap selection ordering is not.

## S-017

- **CR-052 [major] Anchor width contradicts max span.**
  - D-008: `max_span` 4 means a chord can cover 5 frets.
  - D-009 and T-021: anchor "width 4", covering `[fret, fret+3]`.
  - D-018 makes a note outside the window an error (blocks packaging; R2 forbids downgrading it). A span-4 chord cannot be validly anchored at width 4. The D-018 warning "anchor width > 7" implies widening is allowed.
- **CR-053 [major] No default tone and no arrangement metadata values.**
  - D-009 says "single default clean tone per instrument" with no gear, knobs or tone key. `tests/fixtures/rsnet/integration_project.json` has distorted amps, not a clean tone.
  - Missing values: arrangement name (Lead, Rhythm or Bass for `--instrument guitar`), `bassPicked`, route mask, priority, scroll speed, tone key and names, and the `arrangementProperties` set.
- **CR-054 [minor] Section and anchor edge cases are undefined.**
  - Section splitting when `noguitar` bars sit inside a 16-bar `riff`; and "Rocksmith's fixed section list", which is not in the repo.
  - Where a new anchor is placed when a note falls outside the window (at that note's fret, or at the minimum of upcoming notes).
  - The exact bend XML encoding is not given.

## S-018

- **CR-055 [major] Contradiction on where tuning is allowed.**
  - D-005 and S-010: parameters are tuned only on the tuning split.
  - S-018 failure: "tune within D-005 on synthetic data only".
  - Two writers of `a2rs/params.json` with different data. T-040 checks a tuning log.
- **CR-056 [minor] The work-directory layout and several outputs are unspecified.**
  - The work-directory file layout and the `<song>` slug rule are not given. The MIDI tempo map for `notes.mid` is not given.
  - The note-density denominator for the D-013 proxies is not defined.

## S-019

- **CR-057 [major] `--resume-from {transcribe,xml}` has two readings.** Reading A: restart at the transcribe stage and re-run everything after it. Reading B: resume after transcription from cached `model_output`.
  - The stage list and `state.json` schema are not given.
  - Input-change invalidation (different params or audio) is not specified.
  - Where the user-edited XML lives for `--resume-from xml` is not stated.

## S-020

- **CR-058 [minor] Vendoring details are unknown.**
  - "Copy `rocksmith/{crypto,psarc,sng}.py`": the upstream layout is only seen via `from rocksmith.psarc import …` in the S5 `run.py`. Whether the other upstream files (`__init__.py`, helpers) are needed is not stated.
  - Vendoring under `a2rs._vendor.rocksmith` may break absolute imports, which would need patches beyond the "single D-003 patch".
- **CR-059 [minor] The warning check may not detect the warning.** "no CryptographyDeprecationWarning under `-W error::DeprecationWarning`". If that class derives from `UserWarning`, this filter does not turn it into an error. I could not verify this offline.

## S-021

- **CR-060 [minor] Port scope is ambiguous.**
  - `from_xml` takes an `ET.Element`, but the F# converters work on `InstrumentalArrangement` types from Rocksmith2014.XML. That reader is not counted in the C-027 "1 118 lines".
  - "beats → … → metadata": the SNG section order is elided.
  - "running T-067 after each section": T-067 is one whole-song comparison.

## S-022

- **CR-061 [blocking] There is no preview WEM and no preview source.**
  - D-010 and `package.build(xml_path, wem_main, wem_preview, …)` need two WEMs. T-025 and D-015 supply one: `--audio-wem tests/fixtures/rsnet/BWV0573_wwise.wem`.
  - Nothing says how the 28 s preview audio is cut from the stem (start from `--preview-start`, fade). The `--preview-start` default is not stated.
  - If main and preview share one WEM id, the BNK ids collide.
- **CR-062 [minor] Several ports have no oracle.** Showlights, the aggregate graph, `appid`, the `toolkit.version` content and the Volume manifest values have no named test.
  - Identifier policy is unspecified: random or deterministic PersistentID/MasterID, and sort values.
- **CR-063 [minor] Art and the placeholder are unspecified.** `--art` PNG size, aspect ratio and crop/resize rules are not defined. "generated placeholder" has no content.
- **CR-064 [minor] T-066/T-073/T-074 depend on the missing IntegrationTests package.** S-022 inputs list `tests/fixtures/rsnet/*`, but that package is not in the hash list (see CR-019).

## S-023

- **CR-065 [blocking] Hosts and accounts are needed with no source.**
  - "developer machines with Wwise" and "Windows (primary)": none is identified, and the implementer has no Windows, macOS or Wine+Wwise host. A-010 requires a user-installed Wwise and an Audiokinetic account.
  - The failure rule is only "All hosts fail → D-015 fallback → BLOCKED (human)". "No host available" is not "fail".
- **CR-066 [minor] Wwise-driver ambiguities.**
  - Which version when several Wwise versions are installed (2019/2021/2022/2023) is not stated. The F# port source may answer it.
  - "Done when: Windows conversion succeeds" has no check (size, header, playable?).
  - T-050 on a developer host that has Wwise needs a mock or override. `WWISEROOT` is the only hook and it is not described as one.
  - The `wwise20XX.zip` templates come from the Rocksmith2014.NET path, which is not given.

## S-024

- **CR-067 [major] T-063 cannot be computed from `verify`'s inputs.** `a2rs verify psarc xml` has no audio input, yet T-063 needs "song length within 0.5 s of audio length". Reading A: compare the manifest to the XML `songLength`. Reading B: decode the WEM, which needs an extra tool, or take the stem as an extra argument.
- **CR-068 [minor] T-068 CI wiring is unspecified.** The `a2rs`-written package the CI job opens comes from where? It needs a Python job whose output the Node job consumes.

## S-030

- **CR-069 [blocking] "one real stem" is not supplied.** There is no stem in the repo, no source, and no licence statement. G-002 says "one user-chosen real stem", but S-030 runs before the human is involved.
- **CR-070 [major] Real audio is required with no host (see CR-065).**
  - Packages for human testing need real Wwise audio matching the chart. `--audio-wem BWV0573_wwise.wem` would not match.
  - The artist, title and key metadata for the synthetic fixtures are not specified.
  - `results/e2e.json` has no schema, and `out/` and `results/` have no `.gitignore` guidance.

## S-031 / G-002

- **CR-071 [major] The human-handoff mechanism is not defined (see CR-006).** "Hand the PSARCs … to the human": no channel, file location or delivery method. It is also unclear how to deliver binaries that are "not committed".
- **CR-072 [minor] Loading instructions reference undefined things.** "CDLC enabler installed" has no tool name, version or source. Platform, Steam path and which Rocksmith build are not stated.
- **CR-073 [major] R3 needs a GUI and a human.** "Build the same arrangement.xml in DLC Builder (GUI, manual)". An implementing agent cannot run a GUI. Who does it? DLC Builder's version and install are unspecified (C-014 says v3.5.0; the reference was v0.2.2).
- **CR-074 [minor] No loop bound.** `fix: <notes>` leads to R3 and a rebuild, then G-002 again, with no iteration limit.

## S-032

- **CR-075 [major] T-053 has no implementing action.** The step lists T-053 as evidence, but the actions are only T-070, pip-audit and README. Path-traversal sanitising and the DLC-key restriction (`[A-Za-z0-9]{1,32}`) belong to no earlier step. How the DLC key is derived from the title is also undefined.
- **CR-076 [minor] Smaller S-032 gaps.**
  - T-070 needs a "4 threads" machine and a RSS method that works on Windows.
  - R7 "document and escalate": where waivers are recorded is not stated.
  - README must carry licences and the Xi/Manilow citations (CR-039). This branch has no LICENSE for the repo's own code (CR-003).
  - "Performance miss → only basic-pitch batch/hop settings may change": `predict` has no hop parameter that I could confirm.

## S-033

- **CR-077 [minor] "every traceability row complete" is undefined.** `plan/TRACEABILITY.md` has no status column. T-018 appears in no row, and the closing sentence does not list it as mapped to a decision either.
- **CR-078 [minor] Tag publication is ambiguous.** "tag `v0.1.0-rc1`": must it be pushed? "Do NOT publish a GitHub release" does not say whether a pushed tag counts. The branch is undefined (CR-002).

## Count

78 items: **7 blocking** (CR-015, CR-019, CR-021, CR-061, CR-065, CR-069 and, as a duplicate-class, none else; precisely CR-015, 019, 021, 061, 065, 069 = 6), **27 major**, **45 minor**. That is 6 blocking + 27 major + 45 minor = 78, not 7. Corrected tally: **blocking 6, major 27, minor 45, total 78.**

## For the main session (from memory)

The undefined protocol terms (Phase 4, Test Challenge Rule, "Fable (Mythos)", tiers) are probably defined in the user's planning protocol in the qualitycoding/skills repo (from memory). Not verified. If it is attached, CR-004, CR-005 and CR-006 may partly resolve.
