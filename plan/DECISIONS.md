# Decisions, interfaces and decision rules

## Architecture (D-001) — v3: pure Python, no .NET
One Python 3.11 package `a2rs` with CLI `a2rs`. No .NET runtime, SDK or submodule anywhere.

```
stem.wav/flac/ogg
  └─▶ a2rs: decode → transcribe → clean → beat grid → chords → fret map
        └─▶ arrangement.xml (RS2014 instrumental schema; canonical, human-editable, EOF/DLC Builder compatible)
              └─▶ a2rs.sng.from_xml  (Python port of Rocksmith2014.NET Conversion, D-016)
                    └─▶ a2rs.package  (manifest/HSAN/XBlock/graph/BNK/DDS, D-010) + WEM (Wwise, D-019)
                          └─▶ vendored pyrocksmith PSARC writer (D-003) ─▶ out/<song>_p.psarc
  a2rs verify out/<song>_p.psarc work/<song>/arrangement.xml   (T-060..T-069)
```
Why XML stays the canonical intermediate: (1) `--review` users edit it in existing tools; (2) the Rocksmith2014.NET
MIT test suite contains an `instrumental.xml` → `instrumental.sng` pair, which makes the Python converter testable
against a known-correct answer (T-067). Writing SNG straight from FretNotes would lose that oracle.

## Public interfaces (stubs raise NotImplementedError until implemented)

### D-002 Canonical note data
```python
@dataclass(frozen=True)
class NoteEvent:
    onset: float        # seconds, >= 0
    offset: float       # seconds, > onset
    midi: int           # 0..127
    velocity: float     # 0..1 (basic-pitch amplitude)
    bend_cents: tuple[float, ...] = ()  # optional pitch-bend track, may be empty

@dataclass(frozen=True)
class FretNote:
    event: NoteEvent
    string: int         # 0 = lowest string
    fret: int           # 0..max_fret
```
Serialized as `notes.json` with a `provenance` object (D-014).

### Module functions
| Function | Signature | Notes |
|---|---|---|
| `a2rs.audio.load` | `(path: Path) -> tuple[np.ndarray, int]` | mono float32, original SR; rejects non WAV/FLAC/OGG, > 20 min, silent input |
| `a2rs.transcribe.run` | `(audio, sr, instrument, params) -> list[NoteEvent]` | wraps basic-pitch `predict` with instrument ranges (D-005) |
| `a2rs.clean.run` | `(events, instrument) -> list[NoteEvent]` | merge, min duration, bass octave suppression (D-007) |
| `a2rs.beats.grid` | `(audio, sr, bpm=None, first_beat=None, ts=(4,4)) -> BeatGrid` | D-006 |
| `a2rs.chords.group` | `(events, window=0.030) -> list[list[NoteEvent]]` | onset clustering |
| `a2rs.fretmap.solve` | `(groups, tuning, max_fret, capo=0, weights=DEFAULT) -> list[list[FretNote]]` | D-008 |
| `a2rs.arrangement.build` | `(fretted, grid, tuning, meta) -> ET.Element` | D-009 |
| `a2rs.arrangement.validate` | `(xml: ET.Element) -> list[Issue]` | D-018; errors block packaging |
| `a2rs.sng.from_xml` | `(xml: ET.Element) -> construct Container` | D-016; output fed to vendored `Song.build` |
| `a2rs.wwise.convert` | `(wav: Path, out_wem: Path, preview: bool) -> Path` | D-019 |
| `a2rs.package.build` | `(xml_path, wem_main, wem_preview, meta, out_dir) -> Path` | D-010; returns `_p.psarc` path |
| `a2rs.package.verify` | `(psarc: Path, xml: Path) -> VerifyReport` | T-060..T-069 |
| `a2rs.cli.main` | `argv -> int` exit code | D-011 |

## D-003 Packaging library — v3
Container and SNG binary layer: **0x0L/rocksmith @ d21b70b926fca00c7da1409e4ccd488fefac247d** (MIT, ~600 lines,
`construct` + `cryptography`), **vendored** into `a2rs/_vendor/rocksmith/` with its LICENSE, not pip-installed from git.
Evidence: parses and re-writes every real SNG/PSARC fixture byte-identically (S5, C-022); its PSARC output is read
identically by an independent implementation, psarcjs (S6, C-023).
Required patches, each recorded in `a2rs/_vendor/rocksmith/PATCHES.md`:
1. `crypto.py`: import CFB from `cryptography.hazmat.decrepit.ciphers.modes`, falling back to the old path (C-024 note).
2. No other behaviour changes. Any further patch needs a new oracle test first.
Rocksmith2014.NET (MIT) is no longer a dependency. It is used in two ways only: as **source to port** (D-016, D-010, D-019),
and as the origin of **oracle test fixtures** copied into `tests/fixtures/rsnet/` with its LICENSE and pinned by SHA-256
(research/spikes/S5-pyrocksmith-real-fixtures/oracle_fixture_sha256.txt).
Rejected: RSTK (Windows GUI, Wwise 2013, C-016); Rocksmith2014.NET via .NET (dropped by request in v3; kept as fallback F1 in REVIEW.md).

## D-004 Python environment
CPython 3.11; lock in `requirements.lock` generated from the S3 freeze; `setuptools<81` pinned (C-011, C-012).

## D-005 Transcription parameters (initial; tuned only on the tuning split in S-010)
| | guitar | bass |
|---|---|---|
| minimum_frequency (Hz) | 70 | 35 |
| maximum_frequency (Hz) | 1400 | 450 |
| onset_threshold | 0.5 | 0.5 |
| frame_threshold | 0.3 | 0.3 |
| minimum_note_length (ms) | 58 | 80 |
Tuned values are written to `a2rs/params.json` with the tuning-split F1; the held-out split is evaluated **once** with the tuned values.

## D-006 Beat grid (revised in S-001 from spike S10)
1. `librosa.beat.beat_track(hop_length=256)` → raw beats.
2. Onsets: `librosa.onset.onset_detect(hop_length=128, backtrack=False)`.
3. Snap every raw beat to the nearest onset within ±40 ms (else keep it).
4. Fill gaps longer than 1.5 × median inter-beat interval (IBI) by linear interpolation between neighbours, then snap.
5. Extrapolate at both ends with the local IBI (median of the first/last 4 intervals) until the signal edges, snapping each.
6. Bar numbers from `--time-signature` and the first downbeat (`--first-beat`, else the first beat).
Evidence: meets T-017 (all beats within 20 ms) on steady and ±4 % drifting synthetic fixtures (C-031); a global
constant-tempo fit does not (fails at ±2 % drift). Unsteadiness warning: local IBI (5-beat median) varying by more
than 8 % across the song → warn "unsteady tempo — check the beat grid" (IBI CV was useless: 0.013–0.025 at ±2–4 % drift).
If fewer than 8 beats are detected → constant grid at `--bpm` (required then; exit code 3 if absent).

## D-007 Cleaning rules
- Merge same-pitch events whose gap < 30 ms.
- Drop events shorter than the instrument minimum.
- Bass octave suppression: drop event E if another event F with F.midi = E.midi − 12 overlaps ≥ 70 % of E's duration and E.velocity < F.velocity. (Motivated by C-006; verified by T-030.)
- Notes outside the tuning's playable range: if below lowest open string by 1–2 semitones and `--auto-tuning` → choose the drop/down tuning that fits; else drop and count. If dropped fraction > 1 % → exit code 4 with message.

## D-008 Fret mapping (Viterbi)
States for a chord group = all assignments of its notes to **distinct** strings with frets in [capo, max_fret]; span = max(fretted) − min(fretted) ≤ `max_span` (guitar 4, bass 4), open strings excluded from span. Cost of a state: `w_pos·mean_fret + w_span·span + w_open·(−open_count)`; transition cost: `w_move·|centroid_t − centroid_{t−1}| + w_str·string_jumps`. Defaults `w_pos=0.2, w_span=1.0, w_open=0.3, w_move=1.0, w_str=0.2` (to be tuned against GuitarSet string labels in S-010, report-only). If a group has no feasible state → drop the highest-pitched note of the group and retry; count drops. Guarantees: every output note on a real (string, fret) with correct pitch (T-010); no two notes of a chord share a string (T-011); span constraint holds (T-012).

## D-009 Arrangement construction
- ebeats from D-006, measure numbers on downbeats.
- Anchors: one anchor per phrase iteration at min fretted fret (≥1), width 4; new anchor whenever a note falls outside current anchor window.
- Chords: chordTemplates deduplicated by (fret-tuple); handShapes span chord duration.
- Phrases/sections (D-017): `COUNT` phrase at the first beat; `default` phrase iterations every 8 bars; `END` phrase one bar after the last note; one `riff` section per 16 bars, `noguitar` for bars with no notes. Names come from Rocksmith's fixed section list.
- Difficulty (D-017): **flat DD** — exactly one level (difficulty 0) holding every note. No dynamic difficulty in v1.
- Pitch bends: if |bend| ≥ 50 cents sustained ≥ 60 ms → bend technique (bend value in semitones, rounded to 0.5); else ignored.
- Tone: single default clean tone per instrument.

## D-010 Package pipeline (pure Python, `a2rs.package`)
validate XML (D-018; errors → exit 10) → `sng.from_xml` → `Song.build` → WEM main + 28 s preview (D-019, or `--audio-wem`)
→ generate: 2 BNKs (port of SoundBank.fs, 344+68 F# lines), per-arrangement manifest JSON + HSAN (port of
Manifest/AttributesCreation.fs + Techniques.fs, 726 lines), XBlock (port of XBlock.fs, 109), aggregate graph (port of
AggregateGraph/*.fs, 220), showlights XML (port of ShowLightGenerator.fs, 165 — both reference packages contain one), `appid.appid`, `toolkit.version`, the two static `rsenumerable_*.flat` resources (copied, MIT),
album art DDS DXT1 at 64/128/256 px via Pillow (C-025) → vendored `PSARC(crypto=True).build_stream` with **raw** SNG
bytes (it encrypts them itself; pre-encrypting double-encrypts, S5 note) → atomic write `out/<song>_p.psarc`.
Entry names and layout must match the PC package listing recorded in S5 (C-002, T-061), i.e. the Rocksmith2014.NET-built
`IntegrationTests/psarc/test_p.psarc` listing minus vocal/lyric entries. `songs/arr/*.xml` is omitted, as in that package.
Exit codes: 0 ok, 10 validation error, 11 Wwise not found, 12 Wwise failed, 13 package build failed.

## D-011 CLI
```
a2rs STEM --instrument {guitar,bass} [--tuning E] [--capo 0] [--max-fret 22|24]
     [--bpm N] [--first-beat SEC] [--time-signature 4/4] [--auto-tuning]
     [--artist A --title T --album B --year Y --art PNG] [--preview-start SEC]
     [--review] [--resume-from {transcribe,xml}] [--out DIR] [--work DIR] [--seed 0]
```
Exit codes: 0 ok; 2 bad input; 3 beat grid failure; 4 range failure; 5 no notes; 6 packaging failure (message carries codes 10–13); 7 quality proxy hard-fail (D-013).

## D-012 Offline accuracy benchmark (development only; datasets verified in S-001, spike S8)
- Guitar: **GuitarSet v1.1.0** (Zenodo 3371780, CC BY 4.0), `audio_mono-mic.zip` + `annotation.zip` (md5s in S8 README).
  Tuning split: players 00–04 minus the two mis-timed excerpts `04_BN3-154-E_comp`, `04_Jazz1-200-B_comp` (298 excerpts).
  Held-out: player 05, all 60 excerpts.
- Bass: **Slakh2100-redux** (Zenodo 4599666, CC BY 4.0) **test split, all 151 tracks**; every source with
  `inst_class == "Bass"` and `audio_rendered: true`; reference notes from that source's MIDI. Download is one 104.3 GB
  tarball (outside the 10 h compute budget); stream-extract only `test/*/metadata.yaml`, the bass stems and their MIDI.
  Slakh is used for evaluation only (no tuning on it), so there is no bass tuning split: bass uses the guitar-tuned
  thresholds with the D-005 bass frequency range. Results are labelled "synthetic bass" (R-006).
- Metric: `mir_eval.transcription.precision_recall_f1_overlap`, onset tolerance 50 ms, pitch tolerance 50 cents,
  `offset_ratio=None`; micro-average over all notes of the split.
- Report-only: string/fret agreement on GuitarSet among matched notes; **beat accuracy** of D-006 against GuitarSet
  beat annotations (fraction of annotated beats within 20 ms and 70 ms).
- Target (A-004): F1 ≥ 0.70 per instrument. Value recorded at G-001, not frozen.
- Attribution (licence condition): cite Xi et al. 2018 and Manilow et al. 2019 with DOIs in README and in
  `results/benchmark.json`.

## D-013 Runtime quality proxies (no ground truth at runtime)
Computed per song and written to `report.json`:
- note density (notes/s): warn if > 12 (guitar) / > 8 (bass); hard-fail if > 25.
- fraction of events with velocity < 0.2: warn if > 0.3.
- dropped-note fraction from D-007/D-008: warn if > 0.02.
Warn → message + continue. Hard-fail → exit 7 unless `--force`. With `--review`, the tool stops after writing `notes.mid`, `arrangement.xml`, `pianoroll.png`; `--resume-from xml` continues from a user-edited XML (edited in any editor, e.g. EOF or DLC Builder).

## D-014 Provenance
Every `notes.json`, `report.json` and benchmark result embeds: git commit, `requirements.lock` SHA-256, seed, all CLI parameters, UTC timestamp, hostname-free hardware string (`platform.machine()`, CPU count), `OMP_NUM_THREADS`, basic-pitch version and vendored pyrocksmith commit.

## D-015 Wwise in CI
CI (Linux, no Wwise) uses `--audio-wem PATH`. The CI WEM fixture is `BWV0573_wwise.wem` from the Rocksmith2014.NET MIT
test suite (sha256 91746e9c…, S5 oracle list), so no developer-produced fixture is needed. Real Wwise conversion is
verified only on developer hosts (S-023). If Wwise conversion fails on every host → `--audio-wem` becomes the documented
workflow (user converts audio in DLC Builder or Wwise themselves) and SC-1 is downgraded — human decision (BLOCKED).

## D-016 SNG conversion (port)
Port Rocksmith2014.NET `src/Rocksmith2014.Conversion/` (XmlToSng, XmlToSngNote, XmlToSngLevel, ConvertInstrumental,
AccuData, NoteFlagFunctions, Utils — 1 118 F# lines at b87c9a3) to `a2rs/sng/`. Vocals conversion is out of scope.
Correctness oracle (T-067): `from_xml(tests/fixtures/rsnet/instrumental.xml)` must equal
`Song.parse(decrypt(tests/fixtures/rsnet/instrumental.sng))` field-for-field, excluding `metadata.lastConversionDateTime`.
Floats compared exactly after float32 packing (the SNG stores float32). Port function by function; keep the F#
function names in docstrings for traceability.

## D-017 Phrases and flat DD
Python-generated as in D-009. Rationale: Rocksmith2014.NET's PhraseGenerator and DD generator are not ported in v1
(scope). Flat-DD packages are expected to load (C-028, unverified → G-002). Porting the DD generator is a v2 candidate.

## D-018 Arrangement validator (replaces ArrangementChecker)
Errors (block packaging): note fret not inside an active anchor window; chord references a missing template; two notes
of a chord on one string; note outside [0, max_fret]; time not monotonically non-decreasing; missing COUNT/END phrase;
phrase iteration with no phrase; section/phrase outside song length; ebeats not strictly increasing.
Warnings (logged): sustain overlapping next note on same string; anchor width > 7; notes before first beat.

## D-019 Wwise driver
Port of Rocksmith2014.NET `Rocksmith2014.Audio/Wwise/Wwise.fs` + `WwiseFinder.fs` (216 lines): locate WwiseConsole
(2019/2021/2022/2023; Windows `WWISEROOT`/Program Files, macOS /Applications/Audiokinetic, Linux via Wine prefix);
extract the matching MIT template project (`wwise20XX.zip`, vendored into `a2rs/_vendor/wwise_templates/`); copy input WAV
to `Originals/SFX/Audio.wav`; run `WwiseConsole generate-soundbank Template.wproj --platform Windows --language
"English(US)" --no-decode --quiet` with an argument list (never a shell string); copy the WEM from `.cache/Windows/SFX`.
Input WAV: 48 kHz 16-bit stereo (resampled with soundfile/resampy). Audio is **not** normalised. Instead, as in
Rocksmith2014.NET `Volume.fs`, the song/preview volume written to the BNK/manifest is `round(−16 − L, 1)` where L is the
BS.1770 integrated loudness of the file (0.0 if L is −∞); L is computed with pyloudnorm (added to the lock in S-004) and
cross-checked against a port of `LufsMeter.fs` on one fixture (T-069).

## Decision rules for the implementer (if → then)
| # | If | Then |
|---|---|---|
| R1 | A vendored-library behaviour looks wrong | Write an oracle test from a Rocksmith2014.NET fixture that shows it first; only then patch, and log in PATCHES.md + DEVIATIONS.md |
| R2 | D-018 validator reports an error on generated XML | Fix the generator; never downgrade a validator error to a warning |
| R3 | T-060..T-069 pass but G-002 in-game load fails | Build the same arrangement.xml in DLC Builder (GUI, manual); unpack both with the vendored reader; diff entry by entry; fix the differing generator; re-run G-002 |
| R9 | T-067 (SNG oracle) fails | Bisect by SNG section (beats, phrases, …, levels, metadata); fix the port against the F# source; never edit the fixture |
| R4 | Held-out F1 < 0.50 | G-001 decision: stop, or evaluate alternative model (research spike) |
| R5 | 0.50 ≤ F1 < 0.70 | G-001 decision: ship with documented accuracy, or iterate |
| R6 | F1 ≥ 0.70 | Record at G-001; proceed |
| R7 | Dependency CVE (pip-audit) high/critical in a runtime dep | Upgrade within lock if compatible; else document and escalate |
| R8 | Any frozen test believed wrong | Do not edit; write BLOCKED.md with evidence (Test Challenge Rule) |
| Default | Anything else | Most reversible option not expanding scope; log in DEVIATIONS.md; halt instead if it touches frozen tests, security, data integrity, a public interface or integrity |
