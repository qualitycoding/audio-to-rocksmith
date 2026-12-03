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


---

# Cold read — pass 2 (S-002, against commit 28fb673)

Run 2026-12-03 by a fresh-context Sonnet agent. Recorded verbatim.

# Dry-run report (S-004 onward) on `review/plan-v3` @ 28fb673

**Method.** I read HANDOFF.md, then PROTOCOL, REVIEW, PROFILE, ASSUMPTIONS, DECISIONS, PLAN, GATES, ENVIRONMENT, TRACEABILITY, GATE_LOG, MECHANICAL_CHECK, DEVIATIONS, tests/SPEC.md, state.json, claims.json, RISK_REGISTER, and the S5, S8, S10 and S11 spike READMEs.

To check the plan's assumptions I also did the following in the scratchpad (no repo edits):
- Cloned Rocksmith2014.NET @ b87c9a3 and inspected its fixtures, `.fsproj` files, `RandomGenerator`, `SoundBank.fs`, `PackageBuilder.fs` and `Volume.fs`.
- Parsed the BWV0573 WAV and WEM headers.
- Tested outbound network access: GitHub, PyPI, npm and Zenodo respond. `api.nuget.org`, `builds.dotnet.microsoft.com` and `dot.net` do not.
- Measured the sandbox: 2 cores, 7 GB RAM, 60 GB free disk.
- Ran the structural parts of the D-018 rules against the four upstream XML fixtures.
- Ran one web search on the GitHub macOS runner schedule.

Only items I could not resolve by reading the repo are listed. I read COLD_READ.md only after finishing my own pass.

## General

- **CR-201 [major] (human) CI and push capability is unproven.**
  - Evidence: S-003 `freeze.yml`, S-004 `ci.yml`, S-024 `crosscheck.yml`, T-054 and T-068 all need pushed workflows and readable Actions results. PROTOCOL "Credentials" says only "the session's configured git remote".
  - Pushing `.github/workflows/*` normally needs a token with the `workflow` scope, and nothing says the session has one.
  - Reading A: push and poll with `gh`. Reading B: CI-dependent "done when" clauses are unreachable and need human help.

- **CR-202 [minor] Contradictions between files.**
  - `state.json` `steps.S-000` is a bare string. The PROTOCOL checkpoint schema is an object. `freeze`, `env`, `oracle`, `benchmark`, `premortem` and `coldread` keys are absent, and `steps` stops at S-005.
  - `state.json` `phases.1` says "research loop terminated at round 5 (clean round)". DEV-003 says that round was invalid, and `research.rounds` is 3.
  - `state.json` claim counts (corroborated 11, single-source 2) differ from `claims.json` (10 and 3).
  - S-001 "done when: only C-028 …" is false for C-037, which is also load-bearing and unverified.
  - RISK_REGISTER R-012 says "13-level real SNG". PLAN S-005 and C-029 say the XML has 12 levels.
  - The last two sentences of PROTOCOL "Human hand-off" are a duplicated, garbled fragment ("enabler (the human chooses…").
  - There is also a minor mismatch with PLAN S-001 "Done when" wording.

- **CR-203 [minor] The `plan-frozen` tag has no owner.** PROTOCOL says `impl/main` is created "from the commit tagged `plan-frozen` after S-002 passes". No step, HANDOFF line or output creates that tag, and `git tag` is empty. Who tags, and on which commit?

- **CR-204 [major] Frozen tests call APIs that D-002 does not declare, and the halt rule forbids touching public interfaces.**
  - T-067 needs a "per-section comparison API". It appears nowhere else.
  - T-024 needs an XML-to-`FretNote` reader for the `--resume-from xml` run.
  - T-066 and T-077 need a BNK parser, for "output parses" and the DIDX file ID.
  - The two `Meta`-derived helpers are also unnamed.
  - HANDOFF says to halt on "a public interface". Reading A: these are public, so BLOCKED. Reading B: they are test helpers, so invent them.

- **CR-205 [minor] "Binaries are never committed" (PROTOCOL) conflicts with committed binaries.**
  - S-005 commits `.psarc`, `.wem`, `.ogg`, `.wav` and `.flac` fixtures.
  - SPEC says generated fixtures are "committed and hashed". That would include a 20-minute WAV (T-002), a 12-minute fixture (T-028) and a 4-minute fixture (T-070), each tens of MB.
  - Reading A: commit them all. Reading B: generate at test time and hash only the generator.

- **CR-206 [minor] (human) Assets with unverified redistribution rights are committed before any decision.**
  - D-022 flags `rsenumerable_*.flat`, the `wwise20xx.zip` factory `.wwu` files, and BWV0573 (no stated provenance) "for the human".
  - S-005 commits all of them with no gate in between. A-019 (repo licence) is also still unanswered, since the G-000 re-decision did not cover it.

## S-002

- **CR-207 [minor] Independent-round count is inconsistent.**
  - `state.json` says "independent round 1 done".
  - RISK_REGISTER and `round-2-independent.md` call the same review "rounds 2–3".
  - PLAN says "continuing after round-2-independent.md, max 5 counted from the first independent round".
  - Does the file count as 1 or 2 toward the cap of 5?

## S-004

- **CR-208 [major] The CI matrix names retired runners.**
  - S-004 specifies `macos-13` x86-64 and `macos-14`. GitHub's changelog dated 2025-09-19 announced the macos-13 image closing in December 2025. The search also surfaced a macos-14 retirement changelog dated 2026-10-01.
  - Today is 2026-12-03, so these labels likely fail to schedule.
  - "Done when: green on every OS that resolves" does not say whether an unschedulable runner means unsupported or a matrix edit.

- **CR-209 [minor] Locks and `results/env.json` are under-specified.**
  - The sandbox is Linux only. The plan does not say whether `win` and `mac` locks come from `uv pip compile --python-platform …` or from CI.
  - `requirements-bench.lock` (librosa, soundfile) is compiled separately and could resolve differently from the runtime lock it is installed beside. Compile it with the runtime lock as a constraint?
  - `results/env.json` is produced by three CI runners. Nothing says how it reaches the repo.

## S-005

- **CR-210 [blocking] (human) S-005 cannot run in the stated environment.**
  - The .NET SDK and NuGet hosts are not reachable here. Rocksmith2014.NET targets net10.0 and needs NuGet packages (Magick.NET, NAudio, FSharp.*).
  - S-005's own on-failure rule is BLOCKED(human). S-003 depends on S-005, and every step from S-011 on depends on S-003, so S-004 is the only step that can complete.
  - The F# generator `tools/gen_oracles/` must also be written without ever being compiled.
  - Resolution needed: a human-run window, or the plan states that execution halts after S-004.

- **CR-211 [major] (human) The S-005 fallback "option (b) of the G-000 re-decision (structural oracles)" is undefined.**
  - GATE_LOG records only the chosen answers, not the options. PLAN's header no longer lists them.
  - If nobody can run .NET, the implementer cannot know what (b) means, what T-066, T-067, T-073 and T-074 become, or what to freeze.

- **CR-212 [minor] `global.json` does not exist upstream.** D-020, S-005 and A-018 say "SDK version from Rocksmith2014.NET `global.json`". At b87c9a3 there is no `global.json`. Only `<TargetFramework>net10.0</TargetFramework>` exists. Reading A: any .NET 10 SDK. Reading B: pin an exact version and record it.

- **CR-213 [minor] S-005 step 1 paths are shorthand that does not match upstream.**
  - "Preserving the upstream relative path" is the stated rule. The listed names differ from the real layout:
    - `IntegrationTests/psarc/test_p.psarc` is really `tests/Rocksmith2014.IntegrationTests/psarc/...`.
    - `Audio.Tests/` is really `Rocksmith2014.Audio.Tests/`.
    - `res/rsenumerable_*.flat` is really `src/Rocksmith2014.DLCProject/res/` (under `src`, not `tests`).
    - `wwise20xx.zip` is really `src/Rocksmith2014.Audio/Wwise/`.
    - `test.bnk` exists only in `Rocksmith2014.DLCProject.Tests/`.
  - `instrumental_capo.xml` exists upstream and is not listed.
  - It is unclear whether the root is `tests/` or the repo, and whether `src/` files keep the `src/` prefix.

- **CR-214 [minor] D-020 leaves the oracle set open.**
  - The number and names of the hand-built cases and the project-JSON schema are not given.
  - The phrase "100+ phrase iterations avoided" is garbled.
  - `ids.json` must be "parsed from the output", but no BNK or manifest parser exists in the generator.
  - Preview WEM and cover art inputs per case are not named.

## S-003

- **CR-215 [major] The FROZEN header cannot be built as specified.**
  - SPEC: the first line is `# FROZEN <sha256-of-manifest-at-freeze>`. S-003 says every test file is also hashed into `FROZEN_MANIFEST.sha256`.
  - The header content depends on the manifest hash, and the manifest hash depends on the header content. This is circular.
  - Reading A: hash the files excluding the header line. Reading B: use a placeholder hash or a hash of the plan commit.

- **CR-216 [major] Frozen tests need schemas and interfaces that are never defined.**
  - Field names for provenance (D-014, T-072), `notes.json` and `report.json` (T-027 `lead_in`, group histogram, quality proxies).
  - The `params.json` `tuning_log` entry format, and the `results/final_runs.json` and `benchmark.json` keys (T-040, T-041, T-043).
  - The `scripts/benchmark.py` interface the T-040 test would invoke. Only `--final` is named.
  - S-003 writes these tests before S-010 and S-011 define the formats.

- **CR-217 [major] `Project`, `ArrangementInput(xml, tone)` and the project-level generators are undefined.**
  - D-002 gives `Project = Meta + list of ArrangementInput + WEM paths + volumes`. The tone type, volume fields, preview fields and the project-JSON schema are not given.
  - The return types and arguments of `xblock.create`, `manifest.create`, `hsan.create`, `graph.create` and `showlights.create` are not given either. The tests that call them (T-066, T-073, T-074) are frozen in S-003.

- **CR-218 [minor] Two sources of truth for transcription limits.**
  - `TranscribeParams` requires `minimum_frequency` and `maximum_frequency`. D-005 says the frequency range is derived at runtime and not stored.
  - `minimum_note_length_ms` is tuned in `params.json`. D-007 drops events shorter than "the instrument minimum (D-005)", and `clean.run` has no `params` argument.
  - Which value does cleaning use after tuning?

## S-011

- **CR-219 [major] "Done when: those tests green" cannot hold for tests that span steps.**
  - T-053 is one frozen test with parts in S-011 (metadata and key), S-019 (XML bomb, cache), S-024 (512 MB cap) and S-032 ("full run").
  - T-072 spans S-011 and S-018.
  - Unless the tests are split into separately named cases (not stated), S-011 cannot be green.

- **CR-220 [minor] The truncated-FLAC detection rule is missing.** T-002 requires `InputError` for truncated FLAC, but libsndfile often returns the partial audio. Reading A: any decode error. Reading B: compare the header-declared frame count with the decoded frames.

- **CR-221 [minor] Provenance values have no source when installed from a wheel.** D-014 wants the git commit and the `requirements-<os>.lock` SHA-256. A wheel has neither. What value is recorded, and what does T-072 accept?

## S-012

- **CR-222 [major] The bass octave rule can be disabled by D-007 but is asserted by frozen tests.**
  - D-007: if suppression does not raise bass T-023 F1, "the rule is disabled and logged in DEVIATIONS.md".
  - T-030 asserts the suppression behaviour. S-012 "On failure" says T-030 failing means BLOCKED.
  - C-006 gives bass precision 0.667 without suppression, so bass T-023 (F1 ≥ 0.85) is also at risk.
  - Reading A: disable by default, which makes T-030 fail. Reading B: keep the function and its test, and default it off in the pipeline only.

- **CR-223 [major] `bend_cents` has no time base.**
  - `NoteEvent.bend_cents` is a "sampled pitch-bend track" with no sampling interval. D-009 requires "|bend| ≥ 50 cents sustained ≥ 60 ms" and `bendValues.time`.
  - Reading A: basic-pitch frame hop (256/22050 s). Reading B: resampled to a fixed rate.
  - The bend reference (nominal pitch versus note mean) is also unspecified. It is also unspecified what the D-007 merge rule does with two bend tracks.

- **CR-224 [major] There is no channel for "warning only".** T-032 asserts "5 % → warning only" from `clean.run`. `CleanResult(events, tuning, dropped, dropped_fraction)` has no warnings field, and D-013 only says "printed prominently". A test cannot observe a warning without a defined mechanism (logging, `warnings.warn`, stderr or a returned field).

## S-013

- **CR-225 [major] "`--bpm` forced" is ambiguous.**
  - D-006 step 1 says `start_bpm=bpm` with high `tightness`, and also that the grid is "built from it". T-018 says "forced tempo".
  - Reading A: a constant grid at the given BPM, phase-locked to the first onset or `--first-beat`. Reading B: `beat_track` with a strong prior, then the snap, fill and extrapolate steps.
  - What T-018 asserts (IBI within what tolerance?) is undefined. It matters for A-009 ("always overrides").

- **CR-226 [major] D-006a's lead-in formula cancels itself.**
  - The rule computes `lead_in = ceil_beat(first_downbeat + bar − t0)` and then shifts events and beats by `lead_in`. The first downbeat shifts too, so `t0 − first_downbeat` is unchanged and COUNT still contains the note.
  - It does not say whether ebeats are created inside the padded region, or how the first beat and downbeat are chosen. T-027 asserts "COUNT contains no note".

- **CR-227 [minor] Sample rate for beat tracking is unspecified.** `beats.grid(audio, sr, …)` receives the original rate. The spikes (S10) used 22.05 kHz with `hop_length` 256 and 128. At 44.1 or 48 kHz the same hop lengths give different time resolution, and the 20 ms test margin was shown only at 22.05 kHz. Resample or not?

## S-014

- **CR-228 [minor] Chain clustering has no cap.** D-009b chains onsets while each gap ≤ 30 ms, with no limit on total spread or group size. Only the strum extension is bounded (80 ms). A fast legato run could form one cluster of more than 6 notes, with the overflow silently dropped by D-008. Reading A: unbounded. Reading B: chain spread also capped at `strum_max`.

## S-016

- **CR-229 [major] The D-008 cost function has undefined corners, and T-013 compares exact costs.**
  - `string_jumps` is "rounded to integer". Python's `round()` rounds half to even, and half-up differs at .5 means.
  - The first group has no previous group, so is its transition cost 0?
  - The centroid is "carried from the previous group", but what if there is no previous fretted group?
  - Which notes enter the mean string index: all notes, or only fretted ones?

## S-010

- **CR-230 [major] What the benchmark measures is undefined.**
  - D-012 evaluates "note F1" on the pipeline, but not at which stage: raw `basic_pitch` notes, after `clean.run`, or after fretmap drops.
  - `clean` applies a runtime-derived frequency range, the minimum duration and octave suppression.
  - For Slakh bass, notes below E1 or from 5-string basses would be dropped before scoring if cleaned.
  - Which tuning, capo and `--max-fret` apply is also unstated.
  - The result feeds G-001 and SC-4.

- **CR-231 [minor] (human) The compute budget is defined for hardware this environment does not have.**
  - D-012's 10 h budget assumes a 4-core x86-64 CPU with 16 GB. The sandbox has 2 cores and 7 GB.
  - The reduce-the-grid fallback does not help if inference dominates.
  - The 104.3 GB Slakh tarball cannot be resumed once streaming starts. A background command is capped at 2 h.
  - It is unclear what happens if the stream does not finish in the allowed window.

- **CR-232 [minor] T-042 counts do not match the stated exclusions.** GuitarSet "processed + excluded = 358" holds only if the two mis-timed excerpts are removed before counting. D-012 says "excluded" items are listed, which would make it 360 or leave them uncounted.

## S-017

- **CR-233 [major] D-009 attribute names conflict with the frozen XSD.**
  - D-009 sets `routeMask`, and `hammerOn` and `pullOff` in `arrangementProperties`.
  - `tests/schema/instrumental.xsd` has none of these there. The XSD uses `hopo`, and the S9 README says `routeMask` was removed after checking the source.
  - Writing what D-009 says fails T-020, and the XSD cannot be edited (R8).

- **CR-234 [major] E013 `BadDlcKey` cannot be produced by `validate.check(xml)`.**
  - The instrumental XML has no DLC key element. The key lives in Meta or the CLI.
  - T-026 requires "one hand-made XML per code E001–E013". Where does the key sit in that XML, or does `check` take extra arguments?

- **CR-235 [minor] The D-018 "zero errors on the three upstream fixtures" is unverified.**
  - In the fixtures, `arr_lead_RS2.xml` has an ebeat (52.878) after `songLength` (52.478).
  - The END phrase iteration is not last in the lead fixture.
  - Nothing ran D-018 against them, and R2 forbids loosening a rule, so a mismatch would deadlock T-026.

- **CR-236 [minor] Section boundaries versus phrase-iteration boundaries are unverified.** D-009 splits `riff` sections every 16 bars and at `noguitar` bars, while phrase iterations start every `iter` bars. Boundaries need not coincide. XmlToSng maps sections to phrase iterations by time, so the in-game behaviour is unknown. Only G-002 can show it.

## S-018 / S-019 (execution order)

- **CR-237 [blocking] The pipeline glue after the XML is owned by no step, and S-019 precedes the code it needs.**
  - S-018 wires "up to arrangement.xml". S-019 (depends only on S-018) must implement `--resume-from xml` "continuing from SNG conversion".
  - It must also satisfy T-051 ("package content equal with ID fields masked") and T-052 (atomic write of the final `.psarc`).
  - `sng.from_xml`, `package.build` and `wwise.convert` arrive in S-021, S-022 and S-023, which run after S-019.
  - Nothing implements the calls themselves: SNG conversion, package build, preview excerpt, `audio_padded.wav` handling, the post-XML `report.json` fields, or the "pipeline asserts WAV duration (incl. lead-in) equals `songLength`" check from T-063.
  - S-030 has no code outputs.
  - Resolution needed: move S-019's package-level tests after S-022, and add an owning step for the glue (for example, extend S-024 or S-030).

- **CR-238 [minor] T-051 has no kill seam.** "A worker killed (SIGKILL by the test harness) during transcription." There is no worker or fault-injection hook in D-002, so the test can only race a timer. How the harness knows it is "during transcription" is undefined.

## S-022

- **CR-239 [major] `BnkIds` describes one soundbank, but two are written.**
  - `BnkIds` has one `soundbank_id`, `file_id`, `sound_id`, `parent_bus_id`, `action_id`. `bnk.write(project, ids)` and `package.build(..., ids)` take a single instance.
  - In F# (`SoundBank.fs`, `PackageBuilder.fs`) the main and the preview banks each draw their own IDs.
  - T-077 requires distinct file IDs and distinct BNK IDs. T-066 injects "the oracle's IDs".
  - Reading A: `ids` is a pair, or a dict keyed by main and preview. Reading B: the preview IDs are derived from the main ones.

- **CR-240 [minor] Volume: PLAN and DECISIONS disagree on whether to port or use a library, and the rounding differs.**
  - S-022 lists `Audio/Volume/*.fs` as inputs to port (C-027 counts 237 lines). D-019 and S-022 action 4 say to use pyloudnorm.
  - Upstream uses `Math.Round(..., 1, MidpointRounding.AwayFromZero)`, while D-019 says `round(...)`.
  - No spike shows pyloudnorm gives −0.2 on the BWV0573 wav, ogg and flac, so T-069 has no stated fallback.

## S-023

- **CR-241 [minor] "Verified versions" cannot be verified here.** D-019 and A-010 define the supported years as those "verified in S-023". S-023 only has a fake console, so nothing real is verified, and T-050's message must "name the verified versions". `WWISEROOT` as a test hook is described only for Windows, while the Linux and macOS finder uses fixed paths. The preview excerpt is assigned to both S-022 (action 4) and S-023 (action 1).

## S-030

- **CR-242 [blocking] The BWV0573 case (T-025, S-030 step 1) cannot succeed as specified.**
  - D-006a and T-027 say `--audio-wem` with `lead_in > 0` raises `InputError` (exit 2).
  - `BWV0573_wave.wav` is 42.5 s and its first sound above 1 % is at about 0.48 s. D-006a needs `t0 ≥ first_downbeat + bar`, i.e. a bar of at most 0.48 s (hundreds of BPM), so `lead_in` will be above 0.
  - D-015 and S-030 require this exact combination: `--audio-wem BWV0573_wwise.wem` with the matching audio.
  - Instrument, `--tuning` and `--force` for an organ piece are not given. Note range and density may also trigger exit 4 or 7.
  - It is also unproven that the fixture WEM was made from this WAV (D-022 says no stated provenance).
  - Reading A: add a flag that disables padding or shifts the chart instead. Reading B: choose a different fixture. Both need a decision.

## S-032

- **CR-243 [minor] T-070 "excluding Wwise" has no 4-minute WEM.** The only WEM fixture is BWV0573 (42.5 s), and `--audio-length` is trusted rather than parsed. Reading A: reuse that WEM with `--audio-length 240`. Reading B: stub out the audio stages. The reference machine (4 cores) also differs from this sandbox.

## S-033

- **CR-244 [minor] "Both manifests" is ambiguous.** S-003 "both" means the rsnet `MANIFEST.sha256` and `ORACLE_MANIFEST.sha256`. S-033 and HANDOFF also name `FROZEN_MANIFEST.sha256`, and `datasets.sha256` exists. The traceability "Status" column is flipped to `met` by no step, though S-033 requires it.

blocking 3, major 17, minor 24, total 44

(The 17 majors are CR-201, 204, 208, 211, 215, 216, 217, 219, 222, 223, 224, 225, 226, 229, 230, 233, 234, 239. CR-239 is the eighteenth in that list, so the correct figures are: blocking 3 [CR-210, CR-237, CR-242], major 18, minor 23, total 44.)

Corrected final count line: **blocking 3, major 18, minor 23, total 44**

## Previous items still unresolved

Checked against COLD_READ.md, which I read only after finishing the list above.

- **CR-007.** Push and workflow-scope credentials are still not established (see CR-201).
- **CR-008.** `state.json` shape and keys still do not match the checkpoint schema (see CR-202).
- **CR-009.** The boundary of "public interface" is still undefined (see CR-204).
- **CR-016.** The independent-round count is still ambiguous (see CR-207).
- **CR-023.** The T-051 kill mechanism is still unspecified (see CR-238).
- **CR-024.** FROZEN headers now have a format, but it is circular (see CR-215).
- **CR-026.** `Project` and `ArrangementInput` are still undefined (see CR-217). The other types were defined.
- **CR-031.** CI runner details are now specified but the labels are stale (see CR-208).
- **CR-039.** The `tuning_log` schema is still undefined (see CR-216).
- **CR-042.** The T-072 case was fixed. The same "test spans steps" problem remains for T-053 (see CR-219).
- **CR-045.** Pitch-bend unit and time base are still undefined (see CR-223).
- **CR-046.** `--bpm` precedence is now settled, but "forced" is still ambiguous (see CR-225).
- **CR-050.** D-008 terms are mostly defined, but rounding and first-group cases remain (see CR-229).
- **CR-053.** Metadata values are now defined, but `routeMask`, `hammerOn` and `pullOff` conflict with the XSD (see CR-233).
- **CR-054.** Section and phrase-iteration alignment remains open (see CR-236).