# Test specification (NOT FROZEN)

Status: specification only. Test code is written in S-003 against interface stubs, verified red, then frozen
(`tests/FROZEN_MANIFEST.sha256` + CI hash check on ubuntu). C-002 (package entry list), C-008 (schema, S9), C-031 (beat grid, S10),
C-034 (EGSet12) are verified; the oracle files are generated in S-005 before the freeze.

Conventions: pytest; every test docstring cites `Req:`/`Claim:`/`Decision:` IDs; no network except where marked (CI job); fixtures are
generated deterministically by `tests/fixtures/make_fixtures.py` and `make_oracle_xml.py` (seed 0), **committed**, and hashed (generated
audio is hashed as rendered by the locked numpy on ubuntu; other OSes compare tolerances, not hashes). FROZEN header format:
first line `# FROZEN <sha256-of-manifest-at-freeze> — do not edit (Test Challenge Rule)`. Dataset-dependent tests (T-040..T-043) are marked
`@pytest.mark.datasets` and skipped (reported as skipped) when `A2RS_DATASETS` is unset; S-010 runs them with it set.
Exceptions asserted by tests are the D-002 error classes.

## Unit
| ID | Asserts | Enforces |
|---|---|---|
| T-001 | `audio.load` returns mono float32 for WAV/FLAC/OGG fixtures; SR preserved; stereo → channel mean | SC-1, D-002 |
| T-002 | `audio.load` raises `InputError` for: MP3, 0-byte, truncated FLAC, all-zero audio (peak < 1e-4), > 20 min, non-audio bytes with an audio extension (magic-byte check) | security, D-011 |
| T-003 | NoteEvent invariants: offset > onset ≥ 0, 0 ≤ midi ≤ 127 (hypothesis property test) | D-002 |
| T-010 | fretmap: for every FretNote with fret ≥ 1, `tuning[string] + fret == midi`; with fret == 0, `tuning[string] + capo == midi` | D-008 |
| T-011 | fretmap: no two notes of a chord share a string | D-008 |
| T-012 | fretmap: fretted span ≤ max_span for every chord; all frets ∈ {0} ∪ [capo+1, max_fret] | D-008 |
| T-013 | fretmap: for ≤ 8-note sequences, `FretResult.total_cost` ≤ the cost of every enumerated assignment (exhaustive) | D-008 optimality |
| T-014 | fretmap: infeasible chord (7 notes on 6 strings) → highest note dropped, `dropped` count reported | D-008 |
| T-015 | fretmap: capo=2 → every fret ∈ {0} ∪ [3, max]; a note on the open string at pitch tuning+2 is fret 0 | D-008 |
| T-016 | fretmap: bass tuning (28,33,38,43), 4 strings, notes map correctly | A-001 |
| T-017 | beats.grid on the five S10 fixtures (click 120, riff 120, riff 97 offset, ramps 118→122 and 115→125): every true beat within 20 ms of an estimated beat; downbeats every 4th beat | D-006, C-031 |
| T-018 | beats.grid with < 8 beats and no `--bpm` raises `BeatGridError`; with `bpm=100` → constant grid from first onset to audio end; with `bpm` given and beats detected → forced tempo | D-006 |
| T-019 | chords.group: onsets 30 ms apart grouped (inclusive), 31 ms apart not; chain 0/25/50 ms → one cluster; ascending strum with 35 ms gaps over 70 ms → one cluster; non-monotone 70 ms spread → not | D-009b |
| T-027 | lead-in: first note at 0.2 s → `lead_in` pads whole beats, all times shift, COUNT contains no note; `--audio-wem` with lead-in > 0 → `InputError` | D-006a |
| T-030 | clean: bass octave suppression removes the +12 ghost when overlap ≥ 70 % and weaker; keeps genuine octave doubles (overlap < 70 %) | D-007, C-006 |
| T-031 | clean: merge rule and min-duration rule, applied in the D-007 order | D-007 |
| T-032 | clean: out-of-range handling incl. `--auto-tuning` selecting Drop D for a D2 note; dropped fraction 5 % → warning only, 15 % → `RangeError`; 5 % with `--strict` → `RangeError` | D-007 |

## Integration
| ID | Asserts | Enforces |
|---|---|---|
| T-020 | arrangement.build output validates against `tests/schema/instrumental.xsd` | C-008, SC-2 |
| T-021 | arrangement: every fretted note lies within [anchor.fret, anchor.fret + width − 1]; a span-4 chord yields width 5 | D-009 |
| T-022 | arrangement: every chord references an existing chordTemplate; handShapes cover chord times | D-009 |
| T-023 | Synthetic round-trip: known NoteEvents → Karplus-Strong render (S3 method) → full pipeline → onset+pitch F1 ≥ 0.90 guitar, ≥ 0.85 bass | SC-4, C-005, C-006 |
| T-024 | `--review` stops after writing notes.mid, arrangement.xml, pianoroll.png; `--resume-from xml` on the unedited XML yields an identical `FretNote` list (compared as JSON) to the uninterrupted run | D-013 |
| T-025 | `a2rs build` of `BWV0573_wave.wav` with `--audio-wem BWV0573_wwise.wem --audio-length <s>` writes a `_p.psarc` that passes `a2rs verify` | D-010, D-015 |
| T-026 | D-018 validator: one hand-made XML per error code E001–E013 is rejected with that code; `instrumental.xml`, `arr_lead_RS2.xml`, `arr_bass_RS2.xml` give zero errors | D-018 |
| T-028 | arrangement layout: first note after COUNT, END < songLength, ≤ 100 iterations on a 12-minute fixture, ringing last note case | D-009 |
| T-029 | default tone JSON equals the fixture gear lists byte-for-byte | D-009a |

## Package verification and oracles (`a2rs verify`; automated proxy for SC-2/SC-3)
Oracle files are produced by S-005 (D-020) under `tests/oracle/`; `volatile_fields.json` lists every excluded field.
| ID | Asserts |
|---|---|
| T-060 | PSARC opens, TOC decrypts (AES-CFB), all entries decompress (each ≤ 512 MB) | C-001 |
| T-061 | Entry set equals `tests/expected/psarc_entries_{guitar,bass}.json` (from the oracle package) with key/arrangement names substituted; showlights present, `songs/arr/<key>_<arr>.xml` absent | C-002 |
| T-062 | SNG decrypts (AES-CTR) and parses; max-difficulty note+chord count equals XML counts | C-001, C-009 |
| T-063 | Manifest JSON: DLC key, arrangement name, tuning; manifest `SongLength` and SNG metadata `songLength` equal XML `songLength` within 0.01 s; pipeline asserts WAV duration (incl. lead-in) equals `songLength` within 0.5 s | SC-2 |
| T-064 | First and last note times in SNG within 1 ms of XML | SC-3 |
| T-065 | Vendored reader/writer: for every oracle SNG and reference SNG (unpacked, packed_pc, packed_mac, instrumental), decrypt → `Song.parse` → `Song.build` → plaintext byte-identical; PSARC re-pack → re-parse gives identical entry names and decrypted/decompressed content; the `crypto.py` import emits no `CryptographyDeprecationWarning` (filter scoped to that import) | C-022 |
| T-066 | BNK writer: for each oracle case, `bnk.write(project, ids)` with the `BnkIds` parsed from `tests/oracle/ids.json` equals the oracle BNK byte-for-byte; also run with fresh random IDs: output parses and differs from the oracle only at ID positions | D-010, D-020 |
| T-067 | SNG oracle: for each oracle case `sng.from_xml(xml)` equals `Song.parse(oracle.sng)` field-for-field except the D-016 exclusions; `Note.hash` unique per level; per-section comparison API exercised | D-016 |
| T-068 | (CI job, Node; downloads psarcjs) psarcjs opens an `a2rs`-written package produced by the Python job (uploaded as an artifact), lists the same entries, and extracts a decrypted SNG byte-identical to `a2rs verify`'s | C-023 |
| T-069 | Volume: `round(−16 − L, 1) == −0.2` for BWV0573 wav, ogg and flac variants (pyloudnorm) | D-019 |
| T-073 | XBlock writer output for each oracle case equals `package/<case>/gamexblocks/nsongs/<key>.xblock` after XML canonicalisation | D-010, D-020 |
| T-074 | Manifest JSON + HSAN + aggregate graph + showlights + appid + toolkit.version for each oracle case equal the oracle entries except `volatile_fields.json`; the historic IntegrationTests reference package (built by DLC Builder v0.2.2 with DD) is a secondary check on key sets only | D-010, C-030 |
| T-075 | Two packages from different stems with the same filename have different DLC key, PersistentID, MasterID and WEM file IDs; same stem → same key | D-010a |
| T-076 | (developer hosts, `scripts/wwise_selftest.py`; also with a fake WwiseConsole in CI) WEM from `a2rs.wwise` has `RIFF/WAVE`, 48 kHz, 2 channels, `u32@40 == 3`; timeout → `WwiseFailed` | D-019 |
| T-077 | In every produced package: DIDX file ID = WEM entry name = manifest/XBlock reference; main and preview file IDs differ; BNK IDs distinct | D-010a, R-142 |

## Operational / security / performance
| ID | Asserts |
|---|---|
| T-050 | Missing Wwise (fake `WWISEROOT` empty) → exit 11 with a message naming the verified versions and install steps; fake console failing → exit 12 |
| T-051 | A worker killed (SIGKILL by the test harness) during transcription, rerun → resumes from `work/<slug>/state.json`; notes.json and arrangement.xml byte-identical to an uninterrupted run; package content equal with ID fields masked |
| T-052 | Output written atomically (temp + rename); partial files never at the final path |
| T-053 | Path traversal in metadata (`--title ../../x`) sanitised; DLC key must match `[A-Za-z0-9]{5,30}`; `--resume-from xml` with an XML bomb / external entity is rejected (defusedxml); `verify` refuses an entry > 512 MB; cache files load with `allow_pickle=False` |
| T-054 | (CI job with network) `pip-audit -r requirements-linux.lock` shows no high/critical in runtime deps, or a waiver exists in `SECURITY.md` |
| T-070 | 4-min fixture (synthetic, seeded) end-to-end (excluding Wwise) < 30 min and peak RSS < 4 GB at 4 threads (RSS via `resource`/`psutil`; reference machine in `results/perf.json`) |
| T-071 | Determinism: two runs → byte-identical notes.json and arrangement.xml (excluding provenance timestamp and `lastConversionDateTime`) |
| T-072 | Provenance fields of D-014 present in every result file that exists at the time of the test (`notes.json`, `report.json`; `benchmark.json` when produced) |

## Offline benchmark (unknown outcome — procedure frozen, value not frozen)
| ID | Asserts |
|---|---|
| T-040 | Benchmark script follows D-012: fails if EGSet12/Slakh metrics were read during tuning (checks the `params.json` tuning log) or if the `--final` run count is not recorded in `final_runs.json`; cache keys include the lock hash; micro-average computed from summed `match_notes` counts |
| T-041 | `results/benchmark.json` has P, R, F1 per instrument, N notes, bootstrap CI, wall-clock per phase, provenance, dataset hashes |
| T-042 | Validity: processed + excluded equals the split size (GuitarSet 358, EGSet12 12, Slakh 151); excluded items are listed with reasons |
| T-043 | Report-only string/fret agreement present for guitar; GuitarSet value labelled "in-training upper bound"; EGSet12 labelled held-out |

## Computational checks N/A for this domain
Observed order of convergence, conservation laws, elevated-precision recompute, CAS cross-checks: N/A (no discretized PDE or closed-form quantity). Replaced by T-023 (code verification on synthetic known answer) and T-071 (reproducibility).
