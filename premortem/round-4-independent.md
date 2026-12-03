# Pre-mortem round 4 (independent round 2) — against commit 28fb673

Recorded verbatim from a fresh-context Opus reviewer, 2026-12-03.

# Pre-mortem round 4: independent review of plan v3.1 (S-002 round 2)

Run on 2026-12-03 by a fresh-context reviewer. Repo `/home/claude/a2rs`, branch `review/plan-v3` @ 28fb673. No repository file was edited.

## Scope and method

**What I read:**
- HANDOFF.md
- plan/PROTOCOL.md, REVIEW.md (v3.1), ASSUMPTIONS.md, DECISIONS.md, PLAN.md, GATES.md, GATE_LOG.md, TRACEABILITY.md, ENVIRONMENT.md, COLD_READ.md (head), MECHANICAL_CHECK.md
- tests/SPEC.md and tests/fixtures/rsnet/integration_project.json
- research/claims.json and research/spikes/S11-egset12/README.md
- premortem/RISK_REGISTER.md and premortem/round-2-independent.md
- .checkpoints/state.json and DEVIATIONS.md

**Reference code.** I cloned Rocksmith2014.NET @ b87c9a3 and 0x0L/rocksmith @ d21b70b into `/tmp` and read them without running anything. In Rocksmith2014.NET I read:
- PackageBuilder, ArrangementImprover, BasicFixes, EOFFixes, PhraseGenerator
- SoundBank, RandomGenerator, ShowLightGenerator, DDS, AttributesCreation, Manifest, XBlock, AggregateGraph
- XmlToSng and the Rocksmith2014.XML C# reader
- `Directory.Packages.props`, `.gitattributes` and the test fixtures

**Local checks (read-only, scratch in /tmp):**
- Parsed the WEM headers of `BWV0573_wwise.wem`, `IntegrationTests/project/BWV0573{,_preview}.wem` and `BWV0573_wave.wav`. I measured durations, `u32@40`, the first-sound time and a coarse spectrum.
- Counted lines in the reference source.
- Compared claim counts between `claims.json` and `state.json`.
- Probed network reachability of the .NET SDK and NuGet hosts.

**Web:**
- The EGSet12 paper (arXiv 2405.14679 v3)
- GitHub changelogs on the macOS runner retirements

**Not checked:**
- Running Rocksmith2014.NET. The SDK and NuGet hosts are refused by this sandbox's proxy (HTTP 403), so S-005 could not be dry-run.
- Any real Wwise run, and game loading.
- basic-pitch inference on BWV0573. The range and density concern in R-205 rests on spectral evidence only.
- Downloading EGSet12 or Slakh.
- Which Wwise versions the Audiokinetic Launcher offers today.

## Table A: status of R-101..R-145

| ID | Status | Evidence |
|---|---|---|
| R-101 | **partial** | D-020/S-005 generate oracles. But `buildPackages` rewrites the XML before conversion (PackageBuilder.fs:243-277), and D-020 never says whether `sng/<case>.sng` comes from `ConvertInstrumental.xmlToSng` or from the package. Same failure class as before (see R-201). C-037 is still unverified. |
| R-102 | resolved | D-016 excludes `Note.hash` and uses CRC32; T-067 adds the uniqueness check. |
| R-103 | **partial** | `BnkIds` (DECISIONS.md:54) is one ID set. A package has two banks, main and preview (PackageBuilder.fs:209-210), each with its own random IDs. `bnk.write(project, ids)` and `package.build(..., ids)` cannot inject both. The structure of `ids.json` is undefined. |
| R-104 | resolved | T-065 reworded to plaintext round trip plus content-identical re-pack; D-003 disclaims byte identity. |
| R-105 | **partial** | S-005 step 1 (PLAN.md:109-112) says "an unpacked SNG" and "BWV0573_{wave.wav,wwise.wem,vorbis.ogg,…}" without naming the files. It omits `IntegrationTests/project/cover.png`, which the generator's DDS step needs (PackageBuilder.fs:378-380). It also omits `BWV0573_flac.flac` by name (T-069) and the 52 s `BWV0573.wem` (see R-205). |
| R-106 | resolved (design) | D-012 makes EGSet12 the held-out set; A-017 and C-033/034/035. Residual risk in R-213 and R-214. |
| R-107 | resolved | D-012: no replacement, "second look" labelling, run counter. |
| R-108 | **partial** | D-010a has the key rule and random IDs. Still missing: ID value ranges; Unicode-aware `alnum`; IDs regenerated on every rebuild of the same song (R-210). |
| R-109 | **partial** | The lead-in arithmetic does not work as written (R-206). The anchor fret is undefined at phrase-iteration starts with no fretted notes (R-207). The rule also makes T-025 unpassable (R-205). E010–E012 were added correctly. |
| R-110 | resolved | D-009 width = max(4, span+1); T-021 span-4 case. |
| R-111 | resolved | D-009a; tone keys checked against `integration_project.json` (Amp_OrangeAD50, Bass_Amp_CH350B); T-029. |
| R-112 | resolved | D-005 runtime-derived range; D-007 exit 4 only above 10 % or with `--strict`; T-032. |
| R-113 | resolved | Order is S-004 → S-005 → S-003, and S-010 ← S-012/13/16. Minor residual: T-063's "pipeline asserts WAV duration" sits in S-024, which does not depend on S-018. |
| R-114 | resolved | D-011 has a single exit-code table. |
| R-115 | resolved | C-039 (S12); D-021 and S-020 use the class-specific, import-scoped filter. |
| R-116 | **partial** | The backend is recorded per OS (D-004, S-004). But the S-004 CI matrix (PLAN.md:95) uses macos-13, retired December 2025, and macos-14, retired 2 November 2026. ENVIRONMENT.md:14 still runs `import tensorflow`, which fails on CoreML macOS. |
| R-117 | **partial** | It is only escalated. S-023's actions (PLAN.md:338-341) do not include R-117's own mitigation: record which versions the launcher offers today. No evidence that 2019–2023 are still obtainable. The first real Wwise run is at G-002 (R-216). |
| R-118 | resolved | D-019 header fix and 600 s timeout; T-076. `u32@40 == 3` confirmed on all three fixture WEMs. |
| R-119 | **partial** | T-025 now pairs `BWV0573_wave.wav` with the matching WEM (both 42.48 s, measured). But D-006a forces exit 2 on it (R-205). S-030 step 2 (PLAN.md:373) builds the *synthetic* fixtures `--audio-wem`, and no WEM of synthetic audio exists, so it brings back the audio/chart mismatch. |
| R-120 | **partial** | Showlights are now kept. But the expected listings will contain random WEM names (`audio/windows/<fileID>.wem`, SoundBank.fs:290), and T-061 (SPEC.md:53) substitutes only key and arrangement names. |
| R-121 | resolved | D-012 cached `model_output`; budget defined. |
| R-122 | resolved | D-012 summed `match_notes`; `requirements-bench.lock`; `datasets.sha256`. |
| R-123 | resolved | D-005, R11, S-018 on-failure. Related ordering gap in R-217. |
| R-124 | resolved | D-009, D-014, T-071. |
| R-125 | resolved | D-008; T-010, T-012 and T-015 are consistent. |
| R-126 | resolved | D-009b; T-019. |
| R-127 | **partial (human)** | Assets are listed in D-022. No gate asks the human to decide on `.flat`, `.wwu` or BWV0573 redistribution; G-000 options do not include it. |
| R-128 | resolved | D-021; T-053. |
| R-129 | resolved | T-054 is a CI job; waivers; exit route noted. |
| R-130 | **partial** | C-027's "instrumental XML reader types (~400)" is an estimate, not a `wc`. The reader is C# (Rocksmith2014.XML: 4,538 lines including writers; Note.cs 658, InstrumentalArrangement.cs 637, Chord.cs 347). If the oracles go through PackageBuilder, `applyMinimum` (BasicFixes/EOFFixes) must also be ported (R-201, R-208). |
| R-131 | resolved | D-002 project-level generators; oracle cases are instrumental only. |
| R-132 | resolved | D-007: S-012 re-runs S3; the rule is disabled if it does not help. |
| R-133 | **partial** | DEV-003 rule adopted. But C-027 stays "verified" with an estimated component. `state.json` claim counts (corroborated 11, single-source 2) disagree with `claims.json` (10 and 3). |
| R-134 | **partial** | The design is resolved by D-020. Its feasibility is not: no `global.json` exists at b87c9a3; the SDK and NuGet hosts are blocked here; Magick.NET is x64-only (R-204). Exactness is undermined by R-201 to R-203. |
| R-135 | resolved | D-010a and D-014 state non-reproducible packages; T-051/T-071 mask IDs. |
| R-136 | **partial** | The exit-2 rule exists, but it breaks T-025 and the documented no-Wwise workflow (R-205), and the shift rule is self-defeating (R-206). |
| R-137 | resolved | S11 licence, size and annotation format. Label provenance is still open (R-213). |
| R-138 | resolved | R10 with a human host and THIRD_PARTY.md. |
| R-139 | resolved | D-013 and D-007 make the dropped fraction prominent. |
| R-140 | resolved | D-021. |
| R-141 | resolved | D-022 entries; S-005 MANIFEST. |
| R-142 | **partial** | T-066 injects the IDs. But T-077 (SPEC.md:66) asserts "DIDX file ID = WEM entry name = manifest/XBlock reference", and neither manifest nor XBlock references the WEM ID. The manifest references bank names and `Play_<DLCKey>` (AttributesCreation.fs:333-343). The real cross-reference, SongEvent to the BNK event ID, is untested. |
| R-143 | resolved | D-010a documents the behaviour; `--dlc-key`. |
| R-144 | resolved | GATE_LOG re-decision of 2026-12-03. But A-003 now promises "oracles are exact for SNG/BNK/XBlock/manifest", which R-201 to R-203 contradict. |
| R-145 | resolved | Decisions obtained. |

**Totals:** 30 resolved, 15 partial, 0 not resolved.

## Table B: new findings

| ID | Description | Lens | Sev | Lik | Traces to | Suggested mitigation |
|---|---|---|---|---|---|---|
| R-201 | **The generated package oracle is not "from our own XML".** `buildPackages` → `setupInstrumental` (PackageBuilder.fs:243-277) changes the XML before conversion: (a) `PhraseGenerator.generate` runs when iterations ≤ 3 **and** sections ≤ 3, and `instrumental.xml` has 3 and 2, so its phrases are erased and regenerated (PhraseGenerator.fs:293-308); (b) `FixHighDensity` runs when version < 8, and `arr_lead_RS2.xml`/`arr_bass_RS2.xml` are version 7; (c) `ArrangementImprover.applyMinimum` **always** runs, even with ApplyImprovements=false (addIgnores for frets ≥ 23, fixPhraseStartAnchors, chord-note sustain equalisation, phrase-name filtering); (d) DD is generated if `GenerateDD`; (e) Part and tuning are overwritten. Manifest attributes are computed from that mutated SNG (PackageBuilder.fs:67-73). a2rs ports none of this (D-017), so T-067 (if its SNG is taken from the package) and T-074 fail on any case where the mutation changes something. R-101 comes back after the freeze. S-005 step 4's sanity check will also fail on `instrumental.xml` phrase counts. | technical / integrity | Critical | High | D-020, S-005, T-067, T-073, T-074, D-017, C-037 | In D-020, say that SNG oracles come from `ConvertInstrumental.xmlToSng(InstrumentalArrangement.Load(xml))` directly. For package oracles, set `GenerateDD=false`, `ApplyImprovements=false`, `ForcePhraseCreation=false`. Require every package-oracle XML to be a fixed point of `setupInstrumental`: version 8, ≥ 4 iterations or ≥ 4 sections, frets ≤ 22, an anchor at each iteration start, equal chord-note sustains, clean phrase names. Prove it with `SaveDebugFiles=true`, where the debug XML must equal the input. Use the fixture XMLs for SNG oracles only, or port `applyMinimum` (about 150 lines) and apply it in a2rs as well. |
| R-202 | **The showlights oracle is random and silently cached.** ShowLightGenerator draws random fog notes (ShowLightGenerator.fs:49-76). `addShowLights` writes `auto_showlights.xml` next to the arrangement XML only if it is absent (PackageBuilder.fs:290-303), so run 2 reuses run 1's file. The two-run diff therefore never shows the randomness, and T-074's exact showlights comparison can never pass. A stale file is also reused after `make_oracle_xml.py` changes, and the generator writes into the fixture tree after it has been hashed. | technical / integrity | High | High | D-020, S-005, T-074 | Run each case from a fresh temporary copy and delete `auto_showlights.xml` first. Declare fog-note values volatile and compare the beat-derived light structure only, or inject the showlights file. Never let the generator write under `tests/`. |
| R-203 | **Detecting volatile fields by diffing two runs is unsound, and the done-when is circular.** (i) SNG and manifest `LastConversionDateTime` = `DateTime.Now` to the minute (XmlToSng.fs:256, AttributesCreation.fs:411), so two runs in the same minute show no difference. (ii) `fileID = abs(hash name)` uses .NET's per-process string hash (SoundBank.fs:290), so two runs in one process show no difference. (iii) Indented JSON and `XmlWriter` use `Environment.NewLine` (Manifest.fs:42-52, XBlock.fs:100), so the output depends on the OS, which one machine cannot reveal. (iv) S-005 is done when "runs differ only in fields recorded in volatile_fields.json", but that file is *written from* the diff, so the condition is always true. | integrity / reproducibility | High | Med | D-016, D-020, S-005 (PLAN.md:115,119), T-066, T-074 | Before running, pre-declare the expected volatile set with F# line references. Run 2 must be a fresh process at least 61 s later. Compare JSON and XML parsed, with newlines normalised. Record the OS and `dotnet --info` in GENERATOR.md. Any difference outside the pre-declared set means BLOCKED. |
| R-204 | **S-005 is infeasible as written, and S-003 and everything after it wait on a human.** No `global.json` exists at b87c9a3 (A-018, ENVIRONMENT.md, PLAN.md:114 and D-020 all cite one); the projects target net10.0 with FSharp.Core 10.1.201. This sandbox refuses dot.net, builds.dotnet.microsoft.com, dotnetcli.azureedge.net **and api.nuget.org** (tested: HTTP 403). The on-failure text covers only the SDK install, not the NuGet restore. DDS generation uses `Magick.NET-Q8-x64` (x64-only native library; Directory.Packages.props, DDS.fs:5,33) and runs unconditionally at the start of `buildPackages`, so it fails on Apple Silicon or ARM hosts. Fallback option (b), structural oracles, has no test text, so choosing it means another S-002 cycle. | operational / supply chain | High | High | A-018, D-020, S-005, S-003 | Ask the human now: either allowlist those four hosts for this session, or run the generator on an x64 machine. Pin an exact SDK 10.0.x. Add `cover.png` to the copy list. Write option-(b) wording for T-066/T-067/T-073/T-074 now, so the fallback needs no re-review. |
| R-205 | **T-025 (frozen) and the first G-002 package cannot pass.** `BWV0573_wave.wav` has sound from about 0.49 s (measured). D-006 step 5 extrapolates beats to the signal edge, so first_downbeat ≤ 0.49 s and t0 < first_downbeat + bar. That makes lead_in > 0, and with `--audio-wem` D-006a requires exit 2 (DECISIONS.md:142-147; SPEC.md:43; PLAN.md:372). The same rule blocks the D-015 "documented `--audio-wem` workflow" for any stem whose first note falls within one bar of the start, which is the normal case. Also, T-025 does not name `--instrument`. About 23 % of the clip's spectral energy is below 80 Hz, with a dominant peak at 43.4 Hz (about F1, below guitar E2), so a guitar run risks exit 4 (> 10 % dropped). | technical / misinterpretation | High | High | T-025, S-030, D-006a, D-015, T-068 | Use `IntegrationTests/project/BWV0573.wem` (52.48 s; measured to be the 42.48 s clip plus 10.00 s) with the wav padded by exactly 10.00 s, and verify the alignment by cross-correlation. Or allow `--audio-wem` when the existing leading silence in the audio is at least the lead-in. Name `--instrument bass` in T-025, or check the dropped fraction before freezing. |
| R-206 | **D-006a's lead-in defeats itself.** Shifting "all event, beat and `--first-beat` times" by lead_in leaves t0 − first_downbeat unchanged, so the condition stays violated. It only works if the grid is re-extended backwards into the padding. Then the default first downbeat ("the first beat") moves by a whole number of *beats*, not bars, so bar lines and phrase boundaries sit off-phase. T-027 does not test the phase. | technical | Medium | High | D-006, D-006a, D-009, T-027 | Pad whole bars. Re-run step 5 backwards after padding. Keep the downbeat phase from the original first downbeat. T-027 asserts the downbeat phase and that a new COUNT bar exists. |
| R-207 | **The anchor fret is undefined.** D-009 (DECISIONS.md:183-185) puts an anchor at *every* phrase-iteration start, with fret = min fretted fret in [t, t + 1 beat]. That is undefined for COUNT, END, `noguitar` bars and open-string passages. | technical | Medium | High | D-009, T-021, D-018 E001 | Copy the active anchor, as EOFFixes.fixPhraseStartAnchors does (EOFFixes.fs:61-89, which skips COUNT and END). Before the first note, use fret 1, width 4. Add a T-021 case. |
| R-208 | **a2rs skips fixes that DLC Builder always applies.** `addIgnores` marks notes on frets ≥ 23 as ignored (BasicFixes.fs:16-38). a2rs defaults to `--max-fret 24` and never sets ignore, so charts can contain notes on frets 23–24 that DLC Builder would mark ignored. The SNG field `MaxNotesAndChordsReal` (XmlToSng.fs:262) also differs from what DLC Builder would produce. | technical / playability | Medium | Med | D-011 `--max-fret`, D-009, D-017 | Default `--max-fret 22`, or port `applyMinimum` and apply it before `sng.from_xml` (this also helps R-201). |
| R-209 | **Interface gaps the test author must invent around (D-002 vs D-018 vs SPEC):** `validate.check(xml)` cannot evaluate E004 (needs max_fret and capo) or E013 (the DLC key is not in the arrangement XML). No function computes the lead-in, although T-027 is a "unit" test; `beats.grid` never sees note onsets, so who sets `BeatGrid.lead_in`? T-024 needs an XML→FretNote reader that is not declared. `CleanResult`, `FretResult`, `Project` and `ArrangementInput` are not defined. T-077 asserts a WEM reference that does not exist (R-142). | misinterpretation | Medium | High | D-002, D-018, T-024, T-026, T-027, T-077 | Amend D-002 before S-003: `check(xml, max_fret, capo, dlc_key)`, `pipeline.apply_lead_in(...)`, and the missing types. Re-target T-077 at manifest `SongBank`/`PreviewBankPath` = BNK entry names, and the HIRC event ID = hash of `Play_<DLCKey>` (case as in AttributesCreation.fs:340-343). |
| R-210 | **The ID policy loses player progress and can overflow.** PersistentID and MasterID are regenerated on every build (D-010a), including `--resume-from xml` after `--review` edits of the same song with the same key. DLC Builder keeps IDs in the project and regenerates them only when phrase levels change (PackageBuilder.fs:305-335). Upstream IDs are non-negative Int32 (`Random.Next()`, `abs(hash)`; RandomGenerator.fs, SoundBank.fs:289-291), but "`secrets.randbits`" has no stated width. Python's `str.isalnum()` accepts non-ASCII letters, so "Björk" passes `alnum` and then fails E013 `[A-Za-z0-9]`, giving exit 10. | operational / technical | Medium | Med | D-010a, T-075, D-018 E013 | Persist the IDs in `work/<slug>/ids.json` and reuse them when the same key is rebuilt. Use `secrets.randbelow(2**31)`. ASCII-fold the key (NFKD, then drop non-ASCII). Add the non-ASCII case to T-053/T-075. |
| R-211 | **The CI matrix names retired runners.** macos-13 was retired in December 2025 and macos-14 on 2 November 2026 (GitHub changelogs). A-008 promises macOS 13+, which cannot be tested. | supply chain / operational | Medium | High | S-004 (PLAN.md:95), A-008, ENVIRONMENT | Use the current arm64 label and the remaining Intel label, if one is still offered; restate the macOS support policy. Fix ENVIRONMENT.md:14. |
| R-212 | **Line endings make hashes and oracles OS-dependent.** Upstream `.gitattributes` is `* text=auto`, and a2rs has no `.gitattributes`. Fixtures copied from a Windows checkout (the human's Wwise host is Windows) become CRLF, so the hashes no longer match the S5 list. Oracle JSON and XML generated on Windows use CRLF (R-203 iii). FROZEN_MANIFEST checks fail on Windows developer checkouts. | reproducibility | Medium | Med | S-005, S-003, T-073, T-074 | Add `.gitattributes` (`tests/** -text`, `*.sng *.psarc *.wem *.bnk binary`). Extract fixtures with `git archive` or `git show` (no checkout conversion). Compare XML and JSON parsed. |
| R-213 | **EGSet12 label provenance is unknown.** The DAFx 2024 paper (arXiv 2405.14679) does not say how the note annotations were made, and a Telecaster has no hexaphonic pickup. Score- or click-derived labels can carry per-note offsets that a global ±50 ms check misses. The cross-correlation estimator (hop, window, maximum lag) is not pre-registered. With 12 pieces, excluding one is high-leverage. | integrity / invalid assumption | Medium | Med | D-012, C-034, S11, T-042 | Pre-register the estimator parameters. Report F1 with and without exclusions, and at 50 and 100 ms onset tolerance. Add a note on annotation provenance to C-034, and ask the dataset authors. |
| R-214 | **Tuning on in-training GuitarSet biases the thresholds.** The model is over-confident on its training data, so tuned thresholds can do worse than the defaults on EGSet12. The plan does not pre-register any comparison with the defaults. | numerical validity | Medium | Med | D-005, D-012, G-001 | Make `--final` also report default-parameter F1 as a pre-registered second row. Or tune on basic-pitch's GuitarSet test split, if its IDs can be recovered from the split code. |
| R-215 | **Pre-registration relies on the honour system.** `final_runs.json` is written by the same script, so it can be reset. T-040 checks a self-reported tuning log. R4–R6 use the point estimate only; there is no pre-registered rule for the CI. | integrity | Medium | Low | D-012, T-040, GATES G-001 | Keep an append-only log committed with each `--final` result: commit hash of `benchmark.py`, `params.json` hash, dataset hashes. CI checks that the count equals the number of commits. Pre-register a CI-based rule, for example `proceed` needs lower bound ≥ 0.50. |
| R-216 | **Real Wwise is first exercised at G-002**, after all implementation and inside the 3-round fix budget. `scripts/wwise_selftest.py` presupposes a full a2rs install (Python 3.11 + TensorFlow) on the human's Windows host. | operational | Medium | Med | S-023, S-031, A-020, R10 | Make the self-test stdlib plus soundfile only. Run it on the human host straight after S-023 as a checkpoint, and record which versions the launcher offers (R-117). |
| R-217 | **S-010 can turn frozen T-023 red.** It writes `params.json` after S-018 may already be green on T-023 (synthetic F1 ≥ 0.90 / 0.85). There is no rule for this, and S-018 may not touch the parameters. | integrity / step order | Low | Med | S-010, S-018, T-023, D-005 | Make T-023 a hard constraint inside the tuning grid; S-010 runs the full suite before writing. |
| R-218 | **Edge cases:** handShapes "min 1 beat" can overlap the next chord (D-009 line 186). END "always < songLength" breaks when the last extrapolated ebeat lands on the audio end. `--audio-length` is required although the WEM sample count sits at fmt+0x18 (measured 2,039,020 samples / 48,000 Hz = 42.48 s), so a typo misaligns songLength. | technical | Low | Med | D-009, D-011, T-063 | Clamp handshapes to the next chord; clamp END to the last ebeat minus 1 ms; read the length from the WEM and warn on mismatch. |
| R-219 | **Harness supply chain and review.** The NuGet restore has no lock file or hashes and pulls a native ImageMagick onto the human's machine. `tools/gen_oracles` is agent-written and reviewed by nobody. Its BuildConfig (GenerateDD, ApplyImprovements, BuilderVersion and Author written into `toolkit.version`, AppId) decides what the oracle is. | security / integrity | Low | Low | D-020, T-074 | Run it in a disposable VM or container. Commit the harness before running and have the reviewer check its config. Set BuilderVersion and Author to a2rs's values so `toolkit.version` is comparable. |
| R-220 | **Bookkeeping drift:** claim counts in `state.json` ≠ `claims.json`; `state.json` lacks the PROTOCOL schema keys and S-000 is a string; RISK_REGISTER R-016 still offers BabySlakh, which D-012 forbids; R-012 and R-017 describe the superseded oracle; PROTOCOL.md:31-32 has a duplicated, broken sentence; S-005 "update the S5 hash list" rewrites committed spike evidence. | integrity | Low | High | .checkpoints, RISK_REGISTER, PROTOCOL, S-005 | Fix all of them. Write a new fixture list instead of editing S5's output. |
| R-221 | **The R3 fallback is confounded.** When the human rebuilds in DLC Builder, it regenerates phrases (≤ 3 iterations and ≤ 3 sections), applies improvements and generates DD by default. Most of the diff is unrelated to the bug. | operational | Low | Med | R3, G-002 | The R3 instructions name the exact DLC Builder settings (DD off, improvements off) and an XML with ≥ 4 iterations. |
| R-222 | **The port size is understated again**, and a parsing detail is unspecified. The reader to port is C#. `TimeCodeFromFloatString` *truncates* to 3 decimals (Utils.cs:86-108), which the Python reader must copy, or T-067 drifts by 1 ms on any input with more than 3 decimals. | technical / operational | Medium | Med | C-027, D-016, S-021 | Re-count the instrumental reader subset with `wc`. Specify truncation. Make `make_oracle_xml.py` include times with 4+ decimals. |

## Claims whose confidence looks wrong

| Claim | Recorded | Should be | Reason |
|---|---|---|---|
| C-027 | verified | corroborated | The "~400" XML-reader figure is an estimate. The code is C# (Rocksmith2014.XML, 4,538 lines), and `applyMinimum` may be needed as well (R-201, R-222). |
| C-037 | unverified | unverified; rewording needed | "A second run differs only in random-ID/timestamp fields" is likely false as worded: showlights randomness is hidden by the cached `auto_showlights.xml`, and newlines depend on the OS (R-202, R-203). The plan treats it as near-certain. |
| C-004 | verified | correct, but cited wrongly | net10.0 is right. A-018, ENVIRONMENT.md, PLAN.md:114 and D-020 rely on a `global.json` that does not exist at b87c9a3. |
| C-034 | verified | verified for licence, counts and format only | The annotation method is undocumented (R-213). Only 3 of the 12 wavs were hashed, which the note admits. |
| (missing) | — | add as unverified | That Wwise 2019/2021/2022/2023 can still be installed through the launcher in December 2026. A-010 and D-019 depend on it. |
| (missing, implied by T-025) | — | add as **refuted** | That BWV0573's first note falls at least one bar after the audio start. Measured first sound is about 0.49 s (R-205). |

## Summary

| Severity | Count | IDs |
|---|---|---|
| Critical | 1 | R-201 |
| High | 4 | R-202, R-203, R-204, R-205 |
| Medium | 12 | R-206 to R-216, R-222 |
| Low | 5 | R-217 to R-221 |
| **Total** | **22** | |

Of the previous findings, 30 are resolved and 15 are partial. The partial ones are R-101, R-103, R-105, R-108, R-109, R-116, R-117, R-119, R-120, R-127, R-130, R-133, R-134, R-136 and R-142.

**Bottom line: the plan cannot be implemented as written.**
- The oracle design that G-000 was re-decided on rests on a step S-005 that cannot run in the agent environment.
- If it is run the obvious way (`buildPackages`), it produces SNG and package oracles from an XML that Rocksmith2014.NET has rewritten (R-201). The showlights would be random and untested (R-202). Two-run diffs miss the timestamp and OS-dependent volatile fields (R-203). The failure mode is the one R-101 had: frozen oracles that the port can never match.
- Separately, frozen T-025 and the first G-002 package are guaranteed to exit 2 under D-006a (R-205).
- S-002's done-when (0 open Critical/High) is not met.

**Needs a human decision:**
- **R-204:** how S-005 gets run (allowlist the SDK and NuGet hosts for this session, or run on an x64 machine); and whether to pre-write the option-(b) fallback.
- **R-201:** the scope choice between requiring fixed-point oracle XMLs and porting `applyMinimum`. Porting adds to the "flat DD / no improver" scope accepted at G-000.
- **R-210:** whether package IDs should persist across rebuilds (a product-behaviour policy).
- **R-127:** redistribution of `.flat`, `.wwu` and BWV0573 (carried over).
- **R-211:** which macOS versions to support.
- **R-216:** when the human can provide a Wwise host before G-002.
- **R-144 follow-up:** the human should be told that A-003's "exact oracles" premise holds only after R-201 to R-203 are fixed.

**Agent-fixable:** R-202, R-203, R-205 (the fixture choice), R-206 to R-209, R-212 to R-215, R-217 to R-222, and the partial items R-103, R-105, R-109, R-119, R-120, R-130, R-133, R-136 and R-142.

**Possible memory items (for the main session):** none new about the user.

Sources:
- [EGSet12 Zenodo record](https://zenodo.org/records/11406378)
- [Pedroza et al., arXiv 2405.14679 v3 (EGSet12 paper)](https://arxiv.org/html/2405.14679v3)
- [DAFx24 paper 99](https://dafx.de/paper-archive/2024/papers/DAFx24_paper_99.pdf)
- [GitHub changelog: macOS 13 runner image closing down](https://github.blog/changelog/2025-09-19-github-actions-macos-13-runner-image-is-closing-down/)
- [GitHub changelog: macOS 14 runner image retirement](https://github.blog/changelog/2026-10-01-github-actions-macos-14-runner-image-retirement)
