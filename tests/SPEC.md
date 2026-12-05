# Test specification (NOT FROZEN)

Status: specification only. Test code is written in S-003 against interface stubs, verified red, then frozen
(`tests/FROZEN_MANIFEST.sha256` + CI hash check on ubuntu). C-002 (package entry list), C-008 (schema, S9), C-031 (beat grid, S10),
C-034 (EGSet12) are verified; the oracle files are generated in S-005 before the freeze.

Conventions: pytest; every test docstring cites `Req:`/`Claim:`/`Decision:` IDs; no network except where marked (CI job); fixtures are
generated deterministically by `tests/fixtures/make_fixtures.py` and `make_oracle_xml.py` (seed 0); only small non-audio outputs are committed and hashed (D-023 item 4); audio is rendered at test time. FROZEN header format:
first line `# FROZEN — see tests/FROZEN_MANIFEST.sha256 — do not edit (Test Challenge Rule)` (constant text; the manifest hashes whole files, so there is no circularity). Generated audio is **not committed** (it would be tens of MB): `make_fixtures.py` renders it at test time into a tmp dir, the generator itself is hashed, and comparisons use tolerances. Only small committed fixtures are hashed (oracle, rsnet, schema, expected). Dataset-dependent tests (T-040..T-043) are marked
`@pytest.mark.datasets` and skipped (reported as skipped) when `A2RS_DATASETS` is unset; S-010 runs them with it set.
Exceptions asserted by tests are the D-002 error classes.

## Unit
| ID | Asserts | Enforces |
|---|---|---|
| T-001 | `audio.load` returns mono float32 for WAV/FLAC/OGG fixtures; SR preserved; stereo → channel mean | SC-1, D-002 |
| T-002 | `audio.load` raises `InputError` for: MP3, 0-byte, truncated FLAC, all-zero audio (peak < 1e-4), > 20 min, non-audio bytes with an audio extension (magic-byte check) | security, D-011 |
| T-003 | NoteEvent invariants: offset > onset ≥ 0, 0 ≤ midi ≤ 127 (hypothesis property test; green at the red run, D-024 item 3) | D-002 |
| T-010 | fretmap: for every FretNote with fret ≥ 1, `tuning[string] + fret == midi`; with fret == 0, `tuning[string] + capo == midi` | D-008 |
| T-011 | fretmap: no two notes of a chord share a string | D-008 |
| T-012 | fretmap: fretted span ≤ max_span for every chord; all frets ∈ {0} ∪ [capo+1, max_fret] | D-008 |
| T-013 | fretmap: for ≤ 8-note sequences, `FretResult.total_cost` ≤ the cost of every enumerated assignment (exhaustive) | D-008 optimality |
| T-014 | fretmap: infeasible chord (7 notes on 6 strings) → highest note dropped, `dropped` count reported | D-008 |
| T-015 | fretmap: capo=2 → every fret ∈ {0} ∪ [3, max]; a note on the open string at pitch tuning+2 is fret 0 | D-008 |
| T-016 | fretmap: bass tuning (28,33,38,43), 4 strings, notes map correctly | A-001 |
| T-017 | beats.grid on the five S10 fixtures (click 120, riff 120, riff 97 offset, ramps 118→122 and 115→125): every true beat within 20 ms of an estimated beat; downbeats every 4th beat | D-006, C-031 |
| T-018 | beats.grid with < 8 beats and no `--bpm` raises `BeatGridError`; with `bpm=100` → constant grid from `first_beat` (default first onset) to audio end, every IBI = 0.6 s (±1e-9); with `bpm` given and beats detectable → the same constant grid, no snapping | D-006 |
| T-019 | chords.group: onsets 30 ms apart grouped (inclusive), 31 ms apart not; chain 0/25/50 ms → one cluster; ascending strum with 35 ms gaps over 70 ms → one cluster; non-monotone 70 ms spread → not | D-009b |
| T-027 | `pipeline.apply_lead_in`: (a) Wwise mode, first note at 0.2 s, 120 bpm 4/4 → pad is a whole number of bars (2.0 s steps), downbeat phase preserved, the lead-in condition holds after the shift; (b) `--audio-wem` mode, condition fails → `InputError`; with `audio_offset` making it hold → ok; with `drop_early` → early notes dropped and counted | D-006a |
| T-030 | clean: bass octave suppression removes the +12 ghost when overlap ≥ 70 % and weaker; keeps genuine octave doubles (overlap < 70 %) | D-007, C-006 |
| T-031 | clean: merge rule and min-duration rule, applied in the D-007 order | D-007 |
| T-032 | clean: out-of-range handling incl. `--auto-tuning` selecting Drop D for a D2 note; n = 200 events: 1 dropped → ok even with `--strict`; 6 dropped (3 %) → ok without `--strict`, `RangeError` with it; 12 dropped (6 %) → warning only without `--strict`; 25 dropped (12.5 %) → `RangeError` (D-024 item 1) | D-007 |

## Integration
| ID | Asserts | Enforces |
|---|---|---|
| T-020 | arrangement.build output validates against `tests/schema/instrumental.xsd` | C-008, SC-2 |
| T-021 | arrangement: every fretted note lies within [anchor.fret, anchor.fret + width − 1]; a span-4 chord yields width 5 | D-009 |
| T-022 | arrangement: every chord references an existing chordTemplate; handShapes cover chord times | D-009 |
| T-023 | Synthetic round-trip (`@linux_tf`): known NoteEvents → Karplus-Strong render (S3 method, seed 0) → `a2rs build --review --bpm 120 --first-beat 0` → `notes.json` `fretted` scored by `mir_eval.transcription.match_notes` (50 ms, 50 cents, `offset_ratio=None`): onset+pitch F1 ≥ the per-instrument thresholds in `tests/fixtures/generated/t023_thresholds.json` (≤ 0.90 guitar, ≤ 0.85 bass; D-026 item 1: fixture contract: 20 bars, 72 monophonic notes at 4.0..39.5 s, `--bpm 120 --first-beat 0`, D-028 item 14) | SC-4, C-005, C-006 |
| T-024 | `--review` stops after writing notes.mid, arrangement.xml, pianoroll.png, notes.json, report.json; `--resume-from xml` on the unedited XML writes `arrangement.regen.xml` whose `FretNote` list (read back with `tests/helpers.arrangement.read_fretnotes`, compared as JSON) is identical to the original `arrangement.xml`'s, and leaves `arrangement.xml` byte-unchanged | D-013 |
| T-025 | `a2rs build BWV0573_wave.wav --instrument guitar --bpm 120 --first-beat 0 --events-json <committed synthetic events_raw.json> --audio-wem BWV0573_wwise.wem` (first note 4 s) writes a `_p.psarc` that passes `a2rs verify`; WEM length read from the header = 42.48 s | D-010, D-015 |
| T-026 | D-018 validator: one hand-made XML per error code E001–E013 is rejected with that code (E004 and E013 via the `max_fret`/`capo`/`dlc_key` arguments); the four upstream fixtures from `tests/fixtures/generated/fixture_facts.json` (per-fixture `max_fret`/`capo`; `instrumental.xml`, `instrumental_capo.xml`, `arr_lead_RS2.xml`, `arr_bass_RS2.xml`) give zero errors among E001–E009 (E010–E012 apply to generated charts only) and W004 fires on the lead fixture | D-018 |
| T-028 | arrangement layout: first note after COUNT, END < songLength, ≤ 100 iterations on a 12-minute fixture, ringing last note case | D-009 |
| T-029 | default tone JSON: parsed-JSON equality of `GearList`, `ToneDescriptors`, `NameSeparator`, `Volume`, `IsCustom` with the fixture, and `Key == "<dlc_key lower>_<guitar|bass>"` (D-024 item 13) | D-009a |

## Package verification and oracles (`a2rs verify`; automated proxy for SC-2/SC-3)
Oracle files are produced by S-005 (D-020) under `tests/oracle/`; `volatile_fields.json` lists every excluded field.
| ID | Asserts |
|---|---|
| T-060 | PSARC opens, TOC decrypts (AES-CFB), all entries decompress (each ≤ 512 MB) | C-001 |
| T-061 | Entry set equals `tests/expected/psarc_entries_{guitar,bass}.json` (from the oracle package) with key/arrangement names substituted and `audio/windows/<digits>.wem` normalised to `<fileid>`; showlights present, `songs/arr/<key>_<arr>.xml` absent | C-002 |
| T-062 | SNG decrypts (AES-CTR) and parses; max-difficulty note+chord count equals XML counts | C-001, C-009 |
| T-063 | Manifest JSON: DLC key, arrangement name, tuning; manifest `SongLength` and SNG metadata `songLength` equal XML `songLength` within 0.01 s; pipeline asserts WAV duration (incl. lead-in) equals `songLength` within 0.5 s | SC-2 |
| T-064 | First and last note times in SNG within 1 ms of XML | SC-3 |
| T-065 | Vendored reader/writer: for every oracle SNG and reference SNG (unpacked, packed_pc, packed_mac, instrumental), decrypt → `Song.parse` → `Song.build` → plaintext byte-identical; PSARC re-pack → re-parse gives identical entry names and decrypted/decompressed content; the `crypto.py` import emits no `CryptographyDeprecationWarning` (filter scoped to that import) | C-022 |
| T-066 | BNK writer: for each oracle package case, `bnk.write(project, ids, "main"/"preview")` with the `BnkIds` from `tests/oracle/package/<case>/ids.json` equals the corresponding oracle BNK byte-for-byte; with fresh random IDs the output parses (`tests/helpers.bnk.parse`) and differs from the oracle only at ID positions. (Structural mode: the historic reference BNK, D-020) | D-010, D-020 |
| T-067 | SNG oracle: for every case listed in `tests/oracle/ORACLE_MANIFEST.sha256` (8 SNG cases incl. `fix_ms`, asserted present) `sng.from_xml(xml)` equals `Song.parse(oracle.sng)` (direct `xmlToSng` output) field-for-field except the D-016 exclusions; `Note.hash` unique per level; per-section comparison via `tests/helpers.sng.compare_sections`; time strings with 4+ decimals are truncated | D-016 |
| T-068 | (CI job, Node; check logic in frozen `tools/crosscheck/check.js`, written in S-003; downloads psarcjs) psarcjs opens an `a2rs`-written package produced by the Python job (uploaded as an artifact), lists the same entries, and extracts a decrypted SNG byte-identical to `a2rs verify`'s | C-023 |
| T-069 | Volume: `a2rs.package.volume.compute(wav) == −0.2` for the BWV0573 wav and flac variants, ogg within ±0.1 unless `tests/fixtures/generated/loudness.json` records `volume` −0.2 (field `volume` of the `ogg` entry, D-027 item 7) (D-025 item 10, D-026 item 6) | D-019 |
| T-073 | XBlock writer output for each oracle case equals `tests/oracle/package/<case>/gamexblocks/nsongs/<key>.xblock` after XML canonicalisation | D-010, D-020 |
| T-074 | Manifest JSON + HSAN + aggregate graph + appid + toolkit.version for each oracle package case equal the oracle entries except `volatile_fields.json`; showlights compared on the beat-derived light structure only (fog notes are random); the historic IntegrationTests reference package (built by DLC Builder v0.2.2 with DD) is a secondary check on key sets only | D-010, C-030 |
| T-075a | (S-022, function-level: `meta.dlc_key`, `package.ids.load_or_draw`) Two packages from different stems with the same filename have different DLC key, PersistentID, MasterID and WEM file IDs; same stem → same key; `load_or_draw` on the same work dir reuses the IDs, `new_ids=True` or a new work dir draws fresh ones; artist/title with non-ASCII letters ("Björk") give a key matching `[A-Za-z0-9]{5,30}`; all IDs < 2³¹ | D-010a |
| T-075b | (S-025, CLI-level) `a2rs build` rebuilt in the same work dir reuses the IDs; `--new-ids` draws fresh ones | D-010a |
| T-076 | (developer hosts, `scripts/wwise_selftest.py`; also with a fake WwiseConsole in CI) WEM from `a2rs.wwise` has `RIFF/WAVE`, 48 kHz, 2 channels, `u32@40 == 3`; timeout → `WwiseFailed` | D-019 |
| T-077 | In every produced package: each BNK's DIDX file ID = its WEM entry name; manifest `SongBank`/`PreviewBankPath` name existing BNK entries; main bank HIRC event ID = `tests/helpers/wwise_hash.py` of `Play_<DLCKey>`, preview bank = the preview event name as `SoundBank.fs` forms it (D-027 item 6); main and preview file and bank IDs are all distinct | D-010a, R-142 |

## Operational / security / performance
| ID | Asserts |
|---|---|
| T-050 | Missing Wwise (fake `WWISEROOT` empty and `A2RS_WWISE_SEARCH=none` on any OS): `a2rs.wwise.convert` raises `WwiseNotFound` (exit_code 11) with a message naming the verified versions and install steps; fake console failing → `WwiseFailed` (12) (library-level, D-025 item 13) |
| T-051 | `fault_hook` raises/`os._exit`s at `transcribe:done`; rerun → resumes from `work/<slug>/state.json`; notes.json and arrangement.xml byte-identical to an uninterrupted run |
| T-052 | `io.atomic_write` writes via temp + `os.replace`; a failure injected mid-write leaves no partial file at the final path |
| T-053a | (S-011) Path traversal in metadata (`--title ../../x`) sanitised; DLC key must match `[A-Za-z0-9]{5,30}`; `--dlc-key` validated |
| T-053b | (S-019) `--resume-from xml` with an XML bomb / external entity is rejected (defusedxml); cache `.npz` files load with `allow_pickle=False`; work dir mode 0700 |
| T-053c | (S-024) `verify` refuses an entry > 512 MB (declared length) without decompressing it |
| T-054 | (CI job with network) `pip-audit -r requirements-linux.lock` shows zero un-waived advisories of any severity (waivers in `SECURITY.md` with the hand-looked-up OSV/GHSA severity) |
| T-070 | 4-min fixture (synthetic, seeded) end-to-end: real transcription to `arrangement.xml` (`--review`) on the 240 s fixture, then packaging with a 240 s stub WEM (D-023 item 14); total time (sum of both phases) < 30 min and peak RSS (maximum of the two phases) < 4 GB at 4 threads (RSS via `resource`/`psutil`; reference machine in `results/perf.json`) |
| T-078 | (S-025) Full run killed at `package:start` (fault hook) and rerun → resumes; the package content equals an uninterrupted run's with ID fields masked; the final `_p.psarc` appears atomically; pipeline asserts WAV duration (incl. lead-in) = `songLength` ± 0.5 s (T-063 pipeline half); `a2rs build` exits 11 (no Wwise, `A2RS_WWISE_SEARCH=none`, no `--audio-wem`), 12 (failing fake console), 14 (corrupted package at verify) (D-027 item 9); build exits 2 with an empty `A2RS_ASSET_DIR` (D-028 item 3); the exit-14 case injects the fault at `verify:start` (D-028 item 12) |
| T-071 | Determinism: two `--review` runs with separate fresh work dirs → byte-identical notes.json and arrangement.xml (excluding provenance timestamp and `lastConversionDateTime`) |
| T-072a | (S-011) `provenance.collect(cli_args)` returns every D-014 field with the SCHEMAS.md types (`"unknown"` accepted for commit) |
| T-072b | (S-018) `notes.json` and `report.json` contain the provenance object and validate against SCHEMAS.md |

## Offline benchmark (unknown outcome — procedure frozen, value not frozen)
| ID | Asserts |
|---|---|
| T-040 | Benchmark script follows D-012: fails if `benchmark.check_tuning_log(params.json)` reports a `set` other than `guitarset-tuning` (EGSet12/Slakh metrics read during tuning) or if the `--final` run count is not recorded in `final_runs.json`; cache keys include the lock hash; micro-average computed from summed `match_notes` counts |
| T-041 | `results/benchmark.json` has P, R, F1 per instrument, N notes, bootstrap CI, wall-clock per phase, provenance, dataset hashes |
| T-042 | Validity: processed + excluded equals the split size (GuitarSet 360 = 358 processed + the 2 pre-excluded mis-timed excerpts listed, EGSet12 12, Slakh 151); excluded items are listed with reasons |
| T-043 | Report-only string/fret agreement present for guitar; GuitarSet value labelled "in-training upper bound"; EGSet12 labelled held-out |

## Computational checks N/A for this domain
Observed order of convergence, conservation laws, elevated-precision recompute, CAS cross-checks: N/A (no discretized PDE or closed-form quantity). Replaced by T-023 (code verification on synthetic known answer) and T-071 (reproducibility).

**v3.3 notes.** Bare `T-053` and `T-072` mean all lettered variants. T-054 = zero un-waived `pip-audit` advisories of any severity (waivers in SECURITY.md). T-074 compares float32 manifest fields after a float32 round-trip. T-032 exercises `clean.run(strict=True)`. T-040 calls the pure helpers in `tests/helpers/benchmark_checks.py`. T-066/T-073/T-074 read per-case inputs from `tests/oracle/package/<case>/`. T-026 also asserts W004 on the lead fixture. Counts: 54 base IDs, 58 with lettered variants (unit 17, integration 9, package/oracle 16, operational/security/perf 12, benchmark 4).

**v3.4 notes.** D-024 wins over any row above. T-003 is green at the red run. T-027 checks `LeadIn.events`. T-019's 31 ms pair has two onsets (strum extension needs three). T-032 uses integer counts (n = 200). T-072b validates the key/type list in `tests/helpers/schemas.py`.

**v3.5 notes.** D-025 wins. T-051/T-071 strip `provenance` before comparing. T-024 and T-051 use `--review`. T-023 thresholds come from spike S14 (S-003). T-026 uses the per-fixture record of S13. T-069's ogg value is ±0.1 unless recorded as −0.2. T-075 has a function-level part (S-022) and a CLI part (S-025).

**v3.6 notes.** D-026 wins. T-023 fixture contract and thresholds: D-026 item 1. T-075 is T-075a (S-022) + T-075b (S-025); counts 54 base / 58 variants (unit 17, integration 9, package/oracle 16, operational 12, benchmark 4). Pipeline tests of S-018/S-019 pass `--review`.
**v3.7 notes (D-027).** T-023 fixture is 20 bars; T-070 fixture contract in D-027 item 13; T-069 reads `volume`; T-077 main/preview event names; T-078 exit codes 11/12/14; oracle XMLs at `tests/oracle/xml/<case>.xml`.
**v3.8 notes (D-028).** Test files are `tests/test_T<nnn>_<slug>.py` (D-028 item 11). T-078 adds: exit 14 via a `verify:start` fault hook (item 12), exit 2 with an empty `A2RS_ASSET_DIR` (item 3). Third-party fixtures are fetched, never committed (item 3).
