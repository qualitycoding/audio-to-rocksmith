# Test specification (NOT FROZEN)

Status: specification only. Test code is written in S-003 against interface stubs, verified red, then frozen
(`tests/FROZEN_MANIFEST.sha256` + CI hash check). C-002 (package entry list), C-008 (schema, S9) and C-031 (beat grid, S10) are verified, so
T-061, T-020 and T-017 can be frozen in S-003 as written.

Conventions: pytest; every test docstring cites `Req:`/`Claim:`/`Decision:` IDs; no network; fixtures generated
deterministically by `tests/fixtures/make_fixtures.py` (seed 0) and hashed; tolerances stated in-line.

## Unit
| ID | Asserts | Enforces |
|---|---|---|
| T-001 | `audio.load` returns mono float32 for WAV/FLAC/OGG fixtures; SR preserved | SC-1, D-002 |
| T-002 | `audio.load` rejects: MP3, 0-byte, truncated FLAC, all-zero audio, > 20 min, non-audio with audio extension → exit code 2 path | security, D-011 |
| T-003 | NoteEvent invariants: offset > onset ≥ 0, 0 ≤ midi ≤ 127 (hypothesis property test) | D-002 |
| T-010 | fretmap: for every FretNote, `tuning[string] + fret == midi` | D-008 |
| T-011 | fretmap: no two notes of a chord share a string | D-008 |
| T-012 | fretmap: fretted span ≤ max_span for every chord; all frets in [capo, max_fret] | D-008 |
| T-013 | fretmap: scale run E2..E4 on guitar — Viterbi total cost ≤ cost of every greedy lowest-fret assignment (exhaustive check on ≤ 8-note sequences) | D-008 optimality |
| T-014 | fretmap: infeasible chord (7 notes on 6 strings) → highest note dropped, count reported | D-008 |
| T-015 | fretmap: capo=2 → no fret < 2 except none; open strings become capo fret | D-008 |
| T-016 | fretmap: bass tuning E1 A1 D2 G2, 4 strings, notes map correctly | A-001 |
| T-017 | beats.grid on the five S10 fixtures (click 120, riff 120, riff 97 offset, ramps 118→122 and 115→125): every true beat within 20 ms of an estimated beat; downbeats every 4th beat | D-006, C-031 |
| T-018 | beats.grid with < 8 beats and no `--bpm` → exit 3; with `--bpm 100` → constant grid | D-006 |
| T-019 | chords.group: onsets within 30 ms grouped; 31 ms apart not grouped | D-009 |
| T-030 | clean: bass octave suppression removes the +12 ghost when overlap ≥ 70 % and weaker; keeps genuine octave doubles (overlap < 70 %) | D-007, C-006 |
| T-031 | clean: merge rule and min-duration rule | D-007 |
| T-032 | clean: out-of-range handling incl. `--auto-tuning` selecting Drop D for a D2 note; > 1 % dropped → exit 4 | D-007 |

## Integration
| ID | Asserts | Enforces |
|---|---|---|
| T-020 | arrangement.build output validates against the schema extracted in S-001 (`tests/schema/instrumental.xsd`) | C-008, SC-2 |
| T-021 | arrangement: anchors cover every fretted note (note fret within [anchor.fret, anchor.fret+width−1]) | D-009 |
| T-022 | arrangement: every chord references an existing chordTemplate; handShapes cover chord times | D-009 |
| T-023 | Synthetic round-trip: known NoteEvents → Karplus-Strong render (S3 method) → full Python pipeline → onset+pitch F1 ≥ 0.90 guitar, ≥ 0.85 bass (tolerance justified by S3: 0.96 / 0.80 before D-007) | SC-4, C-005, C-006 |
| T-024 | `--review` stops after writing notes.mid, arrangement.xml, pianoroll.png; `--resume-from xml` produces identical job JSON from the unedited XML | D-013 |
| T-025 | `a2rs` end to end with `--audio-wem tests/fixtures/rsnet/BWV0573_wwise.wem` on the T-023 guitar fixture writes a `_p.psarc` that passes `a2rs verify` | D-010, D-015 |
| T-026 | D-018 validator: one hand-made XML per error rule is rejected with that rule's code; the Rocksmith2014.NET `instrumental.xml` fixture produces zero errors | D-018 |

## Package verification and oracles (`a2rs verify`; automated proxy for SC-2/SC-3)
| ID | Asserts |
|---|---|
| T-060 | PSARC opens, TOC decrypts (AES-CFB), all entries decompress | C-001 |
| T-061 | Entry set equals `tests/expected/psarc_entries.json` with key/arrangement names substituted (from S5 listing) | C-002 |
| T-062 | SNG decrypts (AES-CTR) and parses; max-difficulty note+chord count equals XML counts | C-001, C-009 |
| T-063 | Manifest JSON: DLC key, arrangement name, tuning, song length within 0.5 s of audio length | SC-2 |
| T-064 | First and last note times in SNG within 1 ms of XML | SC-3 |
| T-065 | Vendored reader/writer: parse → build is byte-identical for every oracle SNG (unpacked, packed_pc, packed_mac, instrumental) and every oracle PSARC; re-pack → re-parse gives identical content | C-022 |
| T-066 | BNK writer reproduces `audio/windows/song_integrationtest.bnk` from the IntegrationTests reference package byte-for-byte, given DLC key `IntegrationTest`, volume −0.2, the WEM id/size from that package; `test.bnk` is read-only: ported `readVolume`/`readFileId` return −8.0 and 1882293402 | D-010, C-030 |
| T-067 | SNG oracle: `sng.from_xml(instrumental.xml)` equals `Song.parse(decrypt(instrumental.sng))` field-for-field, except `metadata.lastConversionDateTime` | D-016 |
| T-068 | (CI job, Node) psarcjs opens an `a2rs`-written package, lists the same entries, and extracts a decrypted SNG byte-identical to `a2rs verify`'s | C-023 |
| T-069 | Volume: pyloudnorm-based value equals the ported `LufsMeter` value within 0.1 on the BWV0573 fixture audio | D-019 |
| T-073 | XBlock writer output for `integration_project.json` equals `gamexblocks/nsongs/integrationtest.xblock` in the reference package after XML canonicalisation | D-010, C-030 |
| T-074 | Manifest JSON + HSAN for `integration_project.json`: identical key sets to the reference package entries (top level and all 71 attribute keys), and equal values for project-derived fields (names, sort values, year, DLC key, IDs, URNs, arrangement name/properties, tuning, song length). DD-dependent fields and conversion timestamps are excluded because the reference was built with DD by DLC Builder v0.2.2 in 2021 (C-030) | D-010 |

## Operational / security / performance
| ID | Asserts |
|---|---|
| T-050 | Missing Wwise → exit 11 with actionable message naming supported versions |
| T-051 | Kill during transcription, rerun → resumes from `work/<song>/state.json`, identical outputs (hash) |
| T-052 | Output written atomically (temp + rename); partial files never at final path |
| T-053 | Path traversal in metadata (`--title ../../x`) sanitized; DLC key restricted to `[A-Za-z0-9]{1,32}` |
| T-054 | `pip-audit -r requirements.lock` shows no high/critical in runtime deps (or documented waiver per R7) |
| T-070 | 4-min fixture (synthetic, seeded) end-to-end (excluding Wwise) < 30 min and peak RSS < 4 GB at 4 threads |
| T-071 | Determinism: two runs → byte-identical notes.json and arrangement.xml (excluding provenance timestamp) |
| T-072 | Provenance fields of D-014 present in every result file |

## Offline benchmark (unknown outcome — procedure frozen, value not frozen)
| ID | Asserts |
|---|---|
| T-040 | Benchmark script runs D-012 procedure exactly; fails if held-out split was used during tuning (checks `params.json` tuning log) |
| T-041 | Output `results/benchmark.json` has P, R, F1 per instrument, N notes, provenance |
| T-042 | Validity: every excerpt processed (no silent skips); count equals split size |
| T-043 | Report-only string/fret agreement present for guitar |

## Computational checks N/A for this domain
Observed order of convergence, conservation laws, elevated-precision recompute, CAS cross-checks: N/A (no discretized PDE or closed-form quantity). Replaced by T-023 (code verification on synthetic known answer) and T-071 (reproducibility).
