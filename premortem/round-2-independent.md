# Pre-mortem rounds 2–3 — independent reviewer (S-002)

Run 2026-12-03 by a fresh-context Opus agent that had not seen the authoring conversation. Recorded verbatim. Its internal "Round 1/Round 2" are plan rounds 2 and 3 (author round 1/1b in round-1.md).

## Scope and method

I read every file in `/home/claude/a2rs` that the brief lists. I cloned both references at their pinned commits into `/tmp/claude-0/s/494162160946/scratchpad/refs/{rsnet,pyrs}` and read the code without running it. I decoded the reference fixtures with readers I wrote myself, kept in `/tmp/claude-0/s/494162160946/scratchpad/tools/`:
- `sngsum.py` and `sngsum_raw.py` summarise an SNG.
- `psarc_extract.py` unpacks a PSARC.
- `reenc.py` tests whether an SNG re-encrypts to the same bytes.
- `anchorcheck.py` checks notes against anchors.

All of them use only the local `cryptography` 50.0.1. I did not run any code from the reference repositories. I made no edits inside the repository.

**What I could not check:**
- Whether the game loads a package (SC-2).
- Any real Wwise run.
- pip-audit results.
- Slakh track counts.
- The exact GuitarSet track IDs inside the basic-pitch training set. I found evidence about how that split was made, but not the list of IDs.

---

## Round 1 — incident reports

### (a) [software] Six months after release: the tool fails badly even though the plan was followed exactly

**Week 1 of implementation.** S-003 copies the seven fixtures in `oracle_fixture_sha256.txt`, and `sha256sum -c` passes. But T-065, T-066, T-069, T-073 and T-074 need files that are not in that list:
- `IntegrationTests/psarc/test_p.psarc`
- `packed_pc.sng` and `packed_mac.sng`
- `arr_lead_RS2.xml` and `arr_bass_RS2.xml`
- `BWV0573_wave.wav`

The implementer adds them ad hoc. The "frozen" suite now pins files that nobody reviewed.

**S-021.** T-067 can never pass. `instrumental.xml` and `instrumental.sng` are not a conversion pair:

| | XML | SNG |
|---|---|---|
| Levels | 12 | 13 |
| Phrases | 3 | 5 |
| Sections | 2 | 4 |
| Tones | 8 | 0 |
| Conversion date | 5-17-20 | 7-18-20 |

The SNG is also dated before Rocksmith2014.NET's converter existed. R9 says "bisect, never edit the fixture", so the port goes round in circles until it hits BLOCKED. Under schedule pressure, the "field-for-field" oracle is quietly narrowed to counts. That is exactly the weakness R-012 said T-067 removed.

**S-022.** T-066 fails as well. Rocksmith2014.NET draws four BNK IDs from `RandomGenerator.next()`, and the file ID is `abs(hash name)` (a .NET string hash, which is randomised per process). Byte-for-byte reproduction is impossible.

**After release.** Users run the tool on the stems their separators produce: `bass.wav`, `guitar.wav`. A-012 builds the DLC key from the filename, and the implementer seeded the ID generator with `--seed 0` to satisfy the plan's determinism culture (D-014, T-071). Every song therefore gets the same DLC key, PersistentID, MasterID and WEM file ID. In the game, songs overwrite each other or play the wrong audio.

**Failures on real songs:**
- When the stem's first note falls on the first beat, it sits inside the COUNT phrase.
- When the last chord rings to the end of the file, D-009 puts END one bar past the song length, so D-018 rejects the arrangement (exit 10).
- D-007 exits with code 4 whenever more than 1 % of notes are out of range. That is common with separation bleed, because D-005's frequency bands go above the playable range.

**Wwise.** New users install the current Wwise (2024.1 or 2025.x). The ported finder only accepts `20(19|21|22|23)` and exits with 11, so SC-1 fails for anyone without an older Wwise.

**macOS.** basic-pitch runs on CoreML rather than TensorFlow on that platform, so results differ by operating system.

### (b) [computational] Twelve months later: the result cannot be reproduced, or proves false

A third party reproduces G-001's guitar F1 and gets the same number. But they also notice that basic-pitch was trained on about 90 % of GuitarSet, split randomly by track rather than by player. The "held-out" player-05 excerpts are therefore mostly training data, so the SC-4 figure is an in-distribution upper bound. On real electric-guitar stems, F1 is far lower.

The documented remedy, G-001 `iterate`, makes this worse. It "burns" player 05 and moves the held-out set to player 04, which was already in the tuning split and is also in basic-pitch's training data.

The bass figure has a related problem. It comes from Slakh, which basic-pitch was also trained on (train split). It is in-distribution and synthetic, and is labelled only "synthetic".

Exact reproduction also fails for three smaller reasons:
- `jams` and `pyyaml` are not in any lock file.
- "Micro-average" is implemented as an average of per-track F1 values.
- The S-018 on-failure rule ("tune within D-005 on synthetic data") changed `params.json` after G-001, so the shipped parameters are not the ones that were benchmarked.

---

## Round 1 — findings

| ID | Short description | Lens | Sev | Lik | Traces to |
|---|---|---|---|---|---|
| R-101 | T-067 fixture is not an XML→SNG pair; the oracle cannot pass | technical / integrity | **Critical** | High | C-029, D-016, T-067, S-021, R9 |
| R-102 | SNG `Note.hash` is F#'s structural `hash`; matching it field-for-field needs FSharp.Core hashing semantics | technical | High | High | D-016, T-067 |
| R-103 | T-066 BNK byte-identity is impossible: four random IDs plus a randomised string-hash file ID | technical | High | High | T-066, D-010, C-030, S-022 |
| R-104 | T-065 "byte-identical" cannot hold for PSARCs or encrypted SNGs | technical / misinterpretation | High | High | T-065, C-022, S-020 |
| R-105 | Fixtures that T-065/066/069/073/074 need are missing from the S5 hash list that S-003 copies | technical / step order | High | High | S-003, C-029 |
| R-106 | GuitarSet (held-out player 05) is mostly inside basic-pitch's training data, so SC-4 is contaminated | invalid research assumption / numerical validity | **Critical** | High | D-012, SC-4, G-001, T-040, A-004 |
| R-107 | The G-001 "burn" rule replaces the held-out set with player 04, which was already used for tuning | integrity | High | Med | GATES G-001, D-012 |
| R-108 | DLC key and ID collisions (filename-derived keys, seeded IDs) | operational / technical | High | High | A-012, D-010, D-014, T-053, T-071 |
| R-109 | Phrase layout: first note inside COUNT; END after song end; >100 iterations; D-018 has no check for any of these | technical | High | High | D-009, D-017, D-018 |
| R-110 | Anchor width 4 vs fret span ≤ 4 (5 frets) conflict | technical | Medium | High | D-008, D-009, T-021, D-018 |
| R-111 | Default tone (gear list) is never specified, but the manifest needs it | technical | High | Med | D-009, D-010, T-074 |
| R-112 | Exit 4 when >1 % of notes are dropped; D-005 bands go above the playable range | numerical validity / operational | High | Med | D-005, D-007, T-032 |
| R-113 | Impossible step order (S-010, S-022, S-003) | misinterpretation | Medium | High | PLAN |
| R-114 | Exit-code conflict: D-011 says 6, T-050 says 11 | misinterpretation | Medium | High | D-010, D-011, T-050 |
| R-115 | `-W error::DeprecationWarning` does not catch `CryptographyDeprecationWarning` | supply chain | Medium | High | C-024, D-003, S-020, R-014 |
| R-116 | macOS on Python 3.11 resolves basic-pitch to CoreML, not TensorFlow | supply chain / reproducibility | Medium | High | C-011, S-004, ENVIRONMENT |
| R-117 | Wwise 2024+ not supported; older versions get retired from the launcher | operational / supply chain | High | Med | A-010, C-015, D-019, T-050 |
| R-118 | D-019 leaves out the WEM header fix; no subprocess timeout | technical / operational | Medium | Med | D-019, S-023 |
| R-119 | T-025/S-030 pair BWV0573 audio with a synthetic chart, so T-063 fails and G-002's sync check means nothing; no preview WEM | misinterpretation | Medium | High | T-025, T-063, S-030, D-015 |
| R-120 | "`songs/arr/*.xml` omitted" contradicts the showlights entry; T-061 listing has two arrangements, the tool makes one | technical / misinterpretation | Medium | High | D-010, T-061 |
| R-121 | 10 h compute budget holds only if model outputs are cached; the plan never says to | compute budget | Medium | Med | S-010, D-012 |
| R-122 | Benchmark dependencies unpinned; micro-average and data subset unspecified | reproducibility | Medium | Med | D-012, D-014, T-041 |
| R-123 | S-018 on-failure retuning can happen after G-001 | integrity | Medium | Low | S-018, S-010 |
| R-124 | T-071 vs `lastConversionDateTime` in the XML | reproducibility | Low | Med | T-071, D-009 |
| R-125 | Capo semantics: T-015 garbled; conflicts with Rocksmith convention and T-010 | misinterpretation | Medium | Med | T-010, T-015, D-008 |
| R-126 | 30 ms chord window splits real strums | technical (playability) | Medium | High | S-014, T-019 |
| R-127 | Licensing of non-code assets and port notices | licensing | Low | Med | S-020, S-022, S-023 |
| R-128 | Smaller security gaps | security | Low | Low | D-019, S-019, S-024 |
| R-129 | pip-audit needs network; TensorFlow pin forces a permanent waiver; Python 3.11 end of life | supply chain | Low | Med | T-054, R7, A-013 |
| R-130 | Port size understated by roughly 1.7k F# lines | operational | Medium | High | C-027, R-015 |
| R-131 | T-073/T-074 need a multi-arrangement, vocals-aware interface that is not declared | misinterpretation | Medium | High | T-073, T-074, D-010 |
| R-132 | Octave-suppression "weaker" condition is not backed by S3 data | invalid assumption | Medium | Med | C-006, D-007, T-030 |
| R-133 | "Verified" assigned from hash lists or narrative; the S-001 "clean round" was invalid | integrity | High | High | C-029, C-012, C-024, C-025, S-001 |

### Detail and evidence

**R-101 — T-067 is impossible.**

Evidence:
- `tests/Rocksmith2014.Conversion.Tests/XmlFilesToSng.fs` only compares converted counts against the XML. `SngFilesToXml.fs` only reads `instrumental.sng`. Nothing in Rocksmith2014.NET asserts that one converts to the other.
- Git history: the SNG was added on 2020-07-19 (`356886ed`). The converter work started on 2020-07-22 (`66c28e21`). Tones were added to the XML on 2020-07-25 (`877dce2d`).
- My decode of the SNG: 294 beats, 5 phrases (COUNT, p1, p2, p3, END), 5 iterations, 4 sections, 13 levels, 0 tones, 5 events, `lastConversionDateTime` = `7-18-20 22:07`.
- The XML: 294 beats, 3 phrases, 3 iterations, 2 sections, 12 levels, 8 tones, 7 events, `5-17-20 15:21`.
- The SNG predates the F# converter, so it was produced by another tool.

Mitigation, in plan/DECISIONS.md D-016 and tests/SPEC.md T-067:
- Drop the exact pair oracle.
- Replace it with T-067a: convert `PSARC.Tests/test_p.psarc`'s `songs/arr/testtest_{lead,rhythm}.xml` (single level, 234 beats) and compare with the `.sng` entries in the same package (1 level, 234 beats, 4 phrases; built by RSTK 2.9.2.1). Require equality on every structural field. List the excluded fields explicitly (`hash`, `lastConversionDateTime`, and any others), and justify each one by citing the F# source.
- Add T-067b: SNG→XML→SNG round trip, using a port of `SngToXml`, on the 13-level `instrumental.sng`.
- Downgrade C-029 (see the claims section).
- Re-run S-002 on the result.

**R-102 — Note hash.** `XmlToSngNote.fs:14`: `let inline private hashNote (note: Note) = hash note |> uint32`. This is F#'s structural hash over a record containing float32 values, an int16 array and a BendValue array.
- Mitigation: add a decision D-016a that `hash` is excluded from oracle equality and computed by a documented Python function (for example, CRC32 of the packed fields).
- Add a test that hashes are unique within a level.
- Do not try to reproduce FSharp.Core hashing.

**R-103 — BNK IDs.** `SoundBank.fs`: lines 69 and 266 and lines 289–291 take `soundbankID`, `soundID`, `parentBusID` and `actionID` from `RandomGenerator.next()`. `fileID = abs <| hash name` (line 290). Decoding the reference BNK gives:

| Field | Value |
|---|---|
| BKHD bank ID | 1883088017 |
| DIDX file ID | 1572044179 |
| Sound ID | 911422953 |
| Parent bus | 1558599759 |
| Action ID | 2069003333 |

The DATA chunk is the first 51 200 bytes of `1572044179.wem`.
- Mitigation: put an `ids: BnkIds | None` parameter on the BNK writer's public signature (plan/DECISIONS.md D-010). T-066 parses those IDs out of the reference BNK, injects them, and then demands byte equality.

**R-104 — T-065.** S5's own `result.json`:
- IntegrationTests package: 1 412 255 bytes in, 1 395 350 bytes after re-pack.
- PSARC.Tests package: 273 754 bytes in, 273 708 after re-pack.
- The library writes entries in reverse-sorted order (`psarc.py`, `sorted(..., reverse=True)`); the reference uses a different order.

`reenc.py` shows that re-encrypting `packed_pc.sng`, `packed_mac.sng`, `instrumental.sng` and `integrationtest_lead.sng` gives different bytes. The reference files carry 492, 492 and 12 159 bytes after the zlib stream, use different compression, and are 1 516 vs 1 571 bytes for the integration lead.
- Mitigation: reword T-065 to "decrypted plaintext → parse → build is byte-identical; PSARC re-pack → re-parse has identical content".

**R-105 — Missing fixtures.** The S5 list holds `PSARC.Tests/test_p.psarc` (dea18f…). It does not hold the IntegrationTests package (`83eebd90…`, checked by me), and it does not hold `packed_{pc,mac}.sng`, `IntegrationTests/project/arr_*_RS2.xml`, `Audio.Tests/BWV0573_wave.wav` (the upstream known answer is −0.2 in `VolumeTests.fs`), the `res/*.flat` files or the `wwise20*.zip` files.
- Mitigation: before S-003, create `tests/fixtures/rsnet/MANIFEST.sha256` listing every file, with its purpose and the test that uses it. Make S-003's done-when check that manifest. Re-target T-069 at the upstream value: `round(-16 - L, 1) == -0.2` for wav, ogg and flac.

**R-106 — Training-data leakage.**
- The Basic Pitch paper (arXiv 2203.09893, Table 1) lists GuitarSet with 648 training and 72 test tracks. That is 720, i.e. 360 excerpts × 2 audio versions, roughly 90/10.
- basic-pitch's dataset code assigns splits by `random.uniform` per `track_id`, with no grouping by player.
- So roughly 90 % of player-05 excerpts were almost certainly in training. The specific IDs are unconfirmed.
- Slakh redux (train split) was also used for training.
- No file in the repository mentions leakage (grep for "leak|contamina|trained on" finds nothing).

Mitigation:
- Add A-017 and C-033 recording the leakage.
- D-012 should label GuitarSet F1 "in-training upper bound".
- SC-4 must be decided on a guitar dataset that does not overlap basic-pitch's training data. This needs a licence check: a research spike in S-001 that re-opens G-000 for the SC-4 definition.

**R-107 — Burn rule.** GATES.md says the new held-out is "player 04 minus two mis-timed (58)". Player 04 is in the D-012 tuning split.
- Mitigation: reserve a split nobody touches from the start (tune on players 00–03, keep 04 sealed), or make "iterate" require a new external dataset.

**R-108 — Collisions.**
- A-012 derives defaults from the filename. Separators commonly emit `bass.wav` and `guitar.wav`.
- T-053 allows 1-character keys, while the reference minimum is 5 (`DLCKey.fs` `MinimumLength = 5`).
- The reference uses random master IDs and `Guid.NewGuid()`. The plan never says how PersistentID, MasterID or the BNK and WEM IDs are generated, and D-014's `--seed 0` invites seeding them.

Mitigation, plan/DECISIONS.md D-010a:
- DLC key = `A2R` + alphanumeric(artist)[:5] + alphanumeric(title)[:5] + the first 8 hex characters of the audio's SHA-256.
- PersistentID = `uuid4()`; MasterID and BNK IDs come from `secrets`. They are never seeded.
- New test T-075: two packages built from different stems with identical filenames differ in key, PersistentID and WEM file ID.

**R-109 — Phrase layout.**
- `InstrumentalChecker.fs:545–558` flags `FirstPhraseNotEmpty` (a note before `PhraseIterations[1]`), `NoEndPhrase`, `MoreThan100Phrases` and `NoteAfterSongEnd`.
- D-009 puts COUNT at the first beat. D-006 step 5 extrapolates beats out to the signal edge, so the first note is usually inside COUNT.
- END is placed "one bar after the last note", which goes past `songLength` when the stem ends on a ringing note.
- Reference layouts put COUNT before the first note: integration lead has COUNT at 9.07 and first note at 10.53; RSTK lead has 4.998 and 7.498.

Mitigation, D-009/D-018:
- COUNT at the first beat. First default iteration at the downbeat at or before the first note. COUNT must contain no notes, which needs at least 1 bar of lead-in (pad the WAV with silence before Wwise, or fail with exit 2 when `--audio-wem` is used).
- END = min(last note end + 1 beat, last ebeat), and below `songLength`.
- Iteration length = max(8 bars, ⌈bars/90⌉).
- Add D-018 errors: FirstPhraseNotEmpty, NoteAfterSongEnd, MoreThan100Phrases.
- The fixtures comply: instrumental.xml COUNT 10.0 / first note 11.5; arr_lead COUNT 9.07 / first note 10.53. T-026 still passes.

**R-110 — Anchor width vs span.** D-008 allows max−min ≤ 4, i.e. 5 frets. D-009 uses width 4, covering frets [f, f+3]. T-021 checks `fret+width−1`. A chord spanning 4 cannot sit inside one width-4 anchor, so D-018 errors and R2 forbids downgrading it.
- Mitigation: anchor width = max(4, span+1), with frets 0 excluded. Add a T-021 case with a span-4 chord.

**R-111 — Default tone.** Reference manifests carry `Tones[]` with a full `GearList` (Amp, Cabinet, Rack, pedals). The project's `Tones` hold the definitions. D-009 only says "single default clean tone".
- Mitigation: add D-009a naming the exact gear JSON for guitar and for bass, with keys taken from base-game gear present in the reference fixture (`Amp_OrangeAD50`, `Cab_OrangePPC212OB_Condenser_Cone`, …). Commit it as `a2rs/_vendor/res/default_tone_{guitar,bass}.json`, with T-074 covering it.

**R-112 — Range drops.** D-005 guitar max is 1 400 Hz (about MIDI 89), above 22- and 24-fret E-standard tops (MIDI 86 and 88). Bass max is 450 Hz (MIDI 69), above a 4-string G2+24 (MIDI 67). Bleed below E1/E2 is dropped unless `--auto-tuning` is set. D-007 then exits 4 above 1 %.
- Mitigation: derive fmin and fmax from the tuning, max fret and capo at runtime. Make the >1 % rule a D-013 warning, with exit 4 only above 10 % or when `--strict` is given. Amend T-032 before freezing.

**R-113 — Step order.**
- S-010 depends only on S-003 and S-011, but it uses `a2rs.transcribe` (S-012), D-006 beat accuracy (S-013) and string/fret agreement for T-043 (S-016).
- S-022's done-when includes T-061 and T-063, which are `a2rs verify` checks implemented in S-024.
- S-003 must collect T-003 (hypothesis) and T-020 (lxml), but the dev lock only arrives in S-004.

Mitigation: S-010 ← S-012, S-013, S-016; move T-061 and T-063 to S-024; move S-004's dev lock to before S-003.

**R-114 — Exit codes.** D-011 says "6 packaging failure (message carries codes 10–13)". D-010 says "11 Wwise not found". T-050 says "exit 11".
- Mitigation: pick one in D-011, and record it before the freeze.

**R-115 — Warning filter.** I checked locally: `CryptographyDeprecationWarning.__mro__` is (`UserWarning`, …). `python -W error::DeprecationWarning -c "from cryptography.hazmat.primitives.ciphers.modes import CFB"` does not raise. The warning text says "will be removed … in 49.0.0", but 50.0.1 still ships it.
- Mitigation: S-020's done-when should use `-W error::cryptography.utils.CryptographyDeprecationWarning`, and T-065 should use `pytest.warns(None)`-style strictness scoped to the cryptography module.

**R-116 — macOS backend.** In S1's `resolve-py3.11-linux.json`, basic-pitch `requires_dist` lists `tensorflow-macos…; python_version > "3.11"` and `coremltools; platform_system == "Darwin"`. On macOS with Python 3.11 that means no TensorFlow and a CoreML backend. ENVIRONMENT's check `import tensorflow` fails there, and S-004's fallback text ("resolving tensorflow-macos") is wrong.
- Mitigation: S-004 records the backend for each operating system. G-001 numbers are valid only for Linux + TensorFlow. T-071 is per operating system.

**R-117 — Wwise versions.** `WwiseFinder.fs:17` uses `Regex.IsMatch(fn, "20(19|21|22|23)")`. `Wwise.fs` maps only those years, and only those four template zips exist. Audiokinetic Q&A threads show older versions being removed from the launcher. I did not confirm whether 2021–2023 are still offered in December 2026.
- Mitigation: S-023 records which versions the launcher offers today. T-050's message gives exact install steps. Add a decision rule: if 2023 cannot be obtained, write a template for the current major and verify it per R-118.

**R-118 — WEM header and timeout.** `Wwise.fs` `fixHeader` writes `3u` at byte offset 40. Every reference WEM I inspected has `u32@40 = 3`. D-019 does not mention this. Upstream waits with no timeout.
- Mitigation: add the header fix to D-019. Add T-076 (developer hosts): WEM from `a2rs.wwise` has `RIFF/WAVE`, 48 kHz, 2 channels and `u32@40 == 3`. Add a 600 s timeout mapped to exit 12.

**R-119 — Fixture audio mismatch.** T-025 uses the BWV0573 WEM (about 52 s) with the T-023 synthetic chart (a few seconds). T-063 requires song length within 0.5 s of the audio length. S-030 builds G-002 packages the same way, so the "chart synced to audio" check has nothing real to check. `--audio-wem` gives no preview WEM.
- Mitigation: add `--audio-wem-preview`. T-025 uses an arrangement rendered from the BWV0573 WAV (T-023 method on that audio). G-002 packages must use Wwise on a developer host and the stem's own audio.

**R-120 — Showlights and T-061.** The reference listing includes `songs/arr/integrationtest_showlights.xml`, but D-010 says "`songs/arr/*.xml` is omitted". T-061's expected set has lead and bass, while the tool emits one arrangement.
- Mitigation: change D-010 to "omit `songs/arr/<key>_<arr>.xml`; keep `songs/arr/<key>_showlights.xml`". Generate `tests/expected/psarc_entries.json` per instrument (6+1 vs 4+1 SNG and manifest entries).

**R-121 — Compute.** GuitarSet is about 3 h of audio. The Slakh test split is about 151 × 4 min ≈ 10 h. S3 suggests CPU inference at roughly 0.1–0.3× real time. Re-running inference for each of 48 configurations is about 0.75 h × 48 ≫ 10 h, and the 12-configuration fallback is also over budget. Caching is valid, because every D-005 parameter is applied after the model.
- Mitigation: in S-010, run inference once per file, then re-threshold the cached `model_output` (key: audio SHA + model hash). Log wall-clock time per phase in `results/benchmark.json`.

**R-122 — Reproducibility.**
- `requirements.lock` has no `jams`, `pyyaml` or `mirdata`.
- mir_eval returns per-track P/R/F, so a micro-average needs summed `match_notes` counts.
- The extracted Slakh subset has no checksums.

Mitigation: add these to `requirements-bench.lock`; specify `match_notes` aggregation in D-012; write `results/datasets.sha256` covering every file used.

**R-123 — Retune after G-001.** The S-018 on-failure rule allows D-005 changes.
- Mitigation: any change to `params.json` after G-001 invalidates G-001 and requires re-running S-010 on a fresh held-out set.

**R-124 — T-071 timestamp.** The XSD requires `lastConversionDateTime`.
- Mitigation: write a fixed value, or the provenance time, and exclude it from T-071.

**R-125 — Capo.** `Midi.fs:11`: `if capo > 0y && fret = 0y then int capo`. So in Rocksmith XML, a capo'd open string is fret 0. T-010's `tuning+fret == midi` breaks for those notes. T-015 reads "no fret < 2 except none".
- Mitigation: rewrite T-015 as "every fret ∈ {0} ∪ [capo, max]; pitch = tuning + (capo if fret == 0 else fret)", and amend T-010 to match.

**R-126 — Strums.** Real strums spread over roughly 20–100 ms. The 30 ms window splits them into consecutive single notes, so the chart has no chords and is often unplayable. Nothing detects this except G-002.
- Mitigation: an adaptive window (up to 80 ms when the onsets rise or fall monotonically across strings); add a report-only GuitarSet "chord recall" metric.

**R-127 — Licensing.**
- The MIT code (pyrocksmith; ports of Rocksmith2014.NET) is fine as long as the notices ship inside the wheel, not only in the README.
- Some assets copied from Rocksmith2014.NET were not written by its author: the Ubisoft-format `rsenumerable_*.flat` files, and Audiokinetic "Factory" `.wwu` files inside every `wwise20*.zip` (3 files each).
- The `BWV0573` recording has no stated provenance.
- The Ubisoft AES keys ship in `crypto.py`.
- The CC BY 4.0 handling is correct.

Mitigation: `THIRD_PARTY.md` listing each asset, its origin and its licence status; ship `LICENSE-Rocksmith2014.NET` in `a2rs/sng/` and `a2rs/package/`.

**R-128 — Security.**
- Wwise runs without a timeout.
- `verify` decompresses entries of attacker-chosen length (5-byte length field) without a limit.
- The work-dir cache format is unspecified (pickle risk).
- XML from `--resume-from` is parsed by the standard library.

Mitigation: timeout; cap entry size at 512 MB; `np.load(..., allow_pickle=False)`; `defusedxml`; extend T-053.

**R-129 — Audit and lifetime.**
- T-054 (pip-audit) needs network access, which conflicts with SPEC's "no network".
- R7 cannot upgrade TensorFlow because of basic-pitch's `<2.15.1` pin.
- Python 3.11 reaches end of life in October 2027.

Mitigation: run T-054 as a CI job rather than pytest; pre-approve a waiver process; record an ONNX backend spike as the exit route.

**R-130 — Port size.** C-027 leaves out files the manifest and package need:

| File | Lines |
|---|---|
| `Common/Manifest/Tone.fs` | 383 |
| `ToneDescriptors.fs` | 203 |
| `Attributes.fs` | 165 |
| `PackageBuilder.fs` | 467 |
| `Preview.fs` + `AudioFader.fs` | 83 |
| `DDS.fs` | 67 |
| Others | — |

That adds roughly 1.7k lines, about 50 % more than the estimate.
- Mitigation: update C-027 and the R-015 sizing.

**R-131 — T-073/T-074 interface.** `integration_project.json` has 4 arrangements (including two vocals tracks) and project tones. D-010's `package.build(xml_path, …)` takes one arrangement. No public interface exists for `xblock.create(project)` or `manifest.create(project, arr)`.
- Mitigation: declare project-level generator functions in DECISIONS.md; scope T-073/T-074 to instrumental entities, or port vocals XBlock paths explicitly.

**R-132 — Octave condition.** S3's `result.json` records pitches only. There are no velocities or overlaps, so "E.velocity < F.velocity" is assumed.
- Mitigation: rerun S3 recording amplitude and overlap; T-030 uses those empirical values.

**R-133 — Research integrity.** C-029 is marked "verified" on the strength of a hash list. C-012, C-024 and C-025 cite narrative text in round markdown with no committed log or script. The round-4/5 adversarial pass "re-examined without new findings" but missed R-101, R-103, R-104 and R-106.
- Mitigation: re-open S-001 for C-029 and the oracle design. Rule: "verified" requires a committed script plus its output.

---

## Round 2 — findings (assuming every Round 1 mitigation is adopted)

| ID | Description | Lens | Sev | Lik | Traces to |
|---|---|---|---|---|---|
| R-134 | The R-101 replacement oracle (PSARC.Tests lead/rhythm) was built by **RSTK 2.9.2.1** (`toolkit.version`), not Rocksmith2014.NET. Equality needs an exclusion list nobody yet knows, which can make T-067a meaningless. The only exact alternative (running .NET once to make an oracle) conflicts with NFR-6 and the G-000 "no .NET" acceptance. | integrity / technical | High | High | T-067, NFR-6, G-000 |
| R-135 | R-103's ID-injection seam and R-108's "random, never seeded IDs" are public-interface and policy changes. They must land in DECISIONS.md before S-003. They also collide with D-014's determinism claims: packages become intentionally non-reproducible, and T-051's "identical outputs (hash)" must exclude package bytes. | misinterpretation | Medium | Med | D-010, D-014, T-051, T-071 |
| R-136 | R-109's lead-in padding cannot apply to `--audio-wem`, because a user-supplied WEM cannot be padded. It also shifts every time relative to user `--first-beat`. Without a rule, the implementer silently mis-aligns charts (SC-3). | technical | Medium | Med | D-006, D-009, D-015 |
| R-137 | R-106/R-107 fixes: candidate non-overlapping guitar datasets are unverified for licence (some are non-commercial), annotations and size. A sealed player-04 reserve still overlaps basic-pitch training, so it fixes R-107 but not R-106. Changing the SC-4 dataset changes a criterion accepted at G-000, and adds download and compute to a 10 h budget. | invalid assumption / compute | High | Med | SC-4, D-012, G-000, G-001 |
| R-138 | R-117's own template for Wwise 2024+ has no oracle, contains Audiokinetic factory files, and needs the R-118 header test on every major version. A wrong template only shows up in game. | supply chain / licensing | Medium | Med | D-019, S-023 |
| R-139 | R-112's relaxed exit 4 can produce charts with heavy silent drops. The D-013 proxy must surface the dropped fraction prominently, and T-032 must change before the freeze. | numerical validity | Low | Med | D-007, D-013, T-032 |
| R-140 | R-115's strict cryptography warning filter will break T-065 if `decrepit` (or construct or librosa) emits new warnings. Scope the filter to the `crypto.py` import only. | supply chain | Low | Med | S-020 |
| R-141 | R-105's additional fixtures bring in the BWV0573 recording (provenance unknown) and Ubisoft `.flat` files. They need hashes plus entries in `THIRD_PARTY.md` (R-127), or a synthetic substitute for T-069. | licensing | Low | Med | T-069, S-003 |
| R-142 | If T-066 masks random-ID bytes instead of injecting them, it cannot catch a wrong ID *position*. It must parse and inject, and also check that DIDX fileID = WEM entry name = manifest/XBlock reference. | technical | Medium | Med | T-066, T-061 |
| R-143 | R-108's key-from-audio-hash creates a new key (a duplicate library entry) when the user re-exports a trimmed or resampled stem. Document this; offer `--dlc-key`. | operational | Low | Med | D-010a |
| R-144 | G-000 accepted A-003 because its consequence read "oracle-tested against MIT fixtures". With T-067 and T-066 weakened (R-101 to R-104, R-134), that premise is materially false. G-000 should be put to the human again, with the corrected oracle coverage and the R-106 SC-4 caveat. | integrity | High | High | A-003, G-000, GATE_LOG |
| R-145 | S-002 done-when ("0 open Critical/High") cannot be reached by agents alone: R-134, R-137 and R-144 need human decisions. Per S-002's on-failure rule, this is BLOCKED/escalation, not continued iteration. | operational | Medium | High | S-002 |

---

## Claims whose verification status is wrong

| Claim | Recorded | Should be | Evidence |
|---|---|---|---|
| **C-029** | verified | **refuted (in part)** | `instrumental.xml` and `.sng` are not a pair: 12 vs 13 levels, 3 vs 5 phrases, different dates, SNG predates the converter. The hash list omits fixtures the tests need. Of its "three PC PSARCs", one (`partially_compressed_test_p.psarc`) holds only an OGG. |
| C-012 | verified | corroborated | Evidence is narrative only (`round-1.md`); no committed log. |
| C-024 | verified | corroborated (true) | Narrative only. I reproduced it on cryptography 50.0.1. |
| C-025 | verified | corroborated | Narrative only; no script or output committed. |
| C-013 | verified | partly unsupported | The claim says "4 threads"; S3 `run.py` sets no thread counts. |
| C-008 | verified | verified for "the writer and fixtures use this structure"; not for "the game requires" | The XSD is built from the writer's vocabulary and a fixture survey. |
| C-027 | verified | numbers correct, scope incomplete | About 1.7k lines left out (R-130). |
| C-020 | verified | fine; cosmetic fix | The claim cites a "mirdata 1.1.0 index"; the evidence file says mirdata 0.3.8 (GuitarSet index 1.1.0). |
| C-022 | verified | correct as worded | But T-065 extends it to byte identity of PSARCs and encrypted SNGs, which S5's own sizes contradict. |

I independently confirmed C-001, C-002, C-030 and C-031. C-028 is correctly marked unverified. An RSTK-built single-level SNG (`testtest_lead.sng`, 1 level, all phrases `maxDiff` 0) supports its plausibility, but that is not evidence the game loads it.

---

## Summary counts by severity

| Round | Critical | High | Medium | Low | Total |
|---|---|---|---|---|---|
| Round 1 (R-101..R-133) | 2 (R-101, R-106) | 11 | 16 | 4 | 33 |
| Round 2 (R-134..R-145) | 0 | 3 (R-134, R-137, R-144) | 5 | 4 | 12 |

**Bottom line:**
- As written, the plan cannot complete. S-021 can never pass T-067, and S-022 can never pass T-066.
- SC-4's planned evidence is contaminated, because basic-pitch was trained on most of GuitarSet.
- Real-world SC-1 and SC-2 are exposed to DLC key and ID collisions, phrase-layout errors and Wwise version availability.
- Three items need a human decision before S-003: R-134, R-137 and R-144.

Sources:
- [Basic Pitch paper (arXiv 2203.09893)](https://ar5iv.labs.arxiv.org/html/2203.09893) and [PDF](https://arxiv.org/pdf/2203.09893)
- [spotify/basic-pitch PR #124 (GuitarSet split code)](https://github.com/spotify/basic-pitch/pull/124/files)
- [cryptography decrepit modes docs](https://cryptography.io/en/latest/hazmat/decrepit/modes/)
- [Audiokinetic Q&A: older Wwise not available in launcher](https://audiokinetic.com/qa/8495/wwise-version-2019-1-9-not-available-for-install-in-launcher) and [legacy downloads 2024.1](https://blog.audiokinetic.com/qa/13646/where-are-the-legacy-downloads-looking-for-2024-1-0-8628)
