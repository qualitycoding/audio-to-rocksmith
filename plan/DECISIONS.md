# Decisions, interfaces and decision rules (v3.1, S-002 amendments)

## D-001 Architecture — pure Python at runtime; .NET only to generate test oracles
One Python 3.11 package `a2rs` with CLI `a2rs`. **No .NET at runtime, in the wheel, or in product CI.** Rocksmith2014.NET
(MIT) is run exactly once on a developer machine in step S-005 to generate reference files from *our own* XML inputs
(D-020); those files are committed and the tool never needs .NET again (G-000 re-decision, 2026-12-03).

```
stem.wav/flac/ogg
  └─▶ a2rs: decode → transcribe → clean → beat grid → chords → fret map
        └─▶ arrangement.xml (RS2014 instrumental schema; canonical, human-editable, EOF/DLC Builder compatible)
              └─▶ a2rs.sng.from_xml  (Python port of Rocksmith2014.NET Conversion, D-016)
                    └─▶ a2rs.package  (manifest/HSAN/XBlock/graph/BNK/DDS/showlights, D-010) + WEM (Wwise, D-019)
                          └─▶ vendored pyrocksmith PSARC writer (D-003) ─▶ out/<song>_p.psarc
  a2rs verify out/<song>_p.psarc --xml work/<slug>/arrangement.xml   (T-060..T-064, T-077)
```
Why XML stays the canonical intermediate: (1) `--review` users edit it in existing tools; (2) the generated oracles (D-020)
take XML as input, so the Python converter is tested against the real F# converter on identical inputs.

## D-002 Types, errors and public interfaces (stubs raise NotImplementedError until implemented)

```python
Tuning = tuple[int, ...]   # MIDI number of each open string, index 0 = lowest string
TUNINGS = {                # named tunings accepted by --tuning (a list of ints is also accepted)
  "guitar": {"E": (40,45,50,55,59,64), "Eb": (39,44,49,54,58,63), "D": (38,43,48,53,57,62), "DropD": (38,45,50,55,59,64)},
  "bass":   {"E": (28,33,38,43),       "Eb": (27,32,37,42),       "D": (26,31,36,41),       "DropD": (26,33,38,43)},
}
AUTO_TUNING_ORDER = ["E", "DropD", "Eb", "D"]   # candidates tried in this order by --auto-tuning (D-007)

@dataclass(frozen=True)
class NoteEvent:
    onset: float; offset: float; midi: int; velocity: float      # s, s (> onset), 0..127, 0..1
    bend_cents: tuple[float, ...] = ()                            # sampled pitch-bend track (cents), may be empty

@dataclass(frozen=True)
class FretNote:
    event: NoteEvent; string: int; fret: int    # string 0 = lowest; fret 0 = open OR capo fret (D-008)

@dataclass(frozen=True)
class BeatGrid:
    beats: tuple[float, ...]          # seconds, strictly increasing, covers the whole audio
    downbeats: tuple[int, ...]        # indices into beats
    ts: tuple[int, int]               # (4, 4) default
    unsteady: bool                    # D-006 warning flag
    lead_in: float                    # seconds of silence prepended to the audio (D-006a)

@dataclass(frozen=True)
class Issue:    code: str; severity: str; message: str; time: float | None   # severity "error" | "warning"; codes in D-018
@dataclass(frozen=True)
class Check:    id: str; passed: bool; detail: str
@dataclass(frozen=True)
class VerifyReport: ok: bool; checks: list[Check]
@dataclass(frozen=True)
class BnkIds:   soundbank_id: int; file_id: int; sound_id: int; parent_bus_id: int; action_id: int   # D-010a
@dataclass(frozen=True)
class Meta:     artist: str; title: str; album: str; year: int; dlc_key: str; art: Path | None
                preview_start: float; arrangement_name: str   # "Lead" (guitar) | "Bass"
@dataclass(frozen=True)
class TranscribeParams:   # loaded from a2rs/params.json (schema_version 1: {"guitar": {...}, "bass": {...}, "tuning_log": [...]})
    minimum_frequency: float; maximum_frequency: float; onset_threshold: float; frame_threshold: float
    minimum_note_length_ms: float; melodia_trick: bool = True; multiple_pitch_bends: bool = True
```
`bend_cents`: basic-pitch returns pitch bends in contour bins (3 bins per semitone, i.e. 33.3 cents/bin); S-012 verifies this
against the basic-pitch source and writes the finding to claims.json before using it.

Errors: `class A2RSError(Exception): exit_code: int`. Subclasses: `InputError`(2), `BeatGridError`(3), `RangeError`(4),
`NoNotesError`(5), `QualityError`(7), `ValidationError`(10), `WwiseNotFound`(11), `WwiseFailed`(12), `PackageError`(13),
`VerifyError`(14). `cli.main` maps them to exit codes; library functions raise them and never call `sys.exit`.

| Function | Signature | Notes |
|---|---|---|
| `a2rs.audio.load` | `(path: Path) -> tuple[np.ndarray, int]` | mono float32 (channel mean), original SR; format by magic bytes (RIFF/WAVE, fLaC, OggS) *and* extension; raises `InputError` for other formats, > 20 min, silent (peak < 1e-4), 0-byte, truncated |
| `a2rs.transcribe.run` | `(audio, sr, instrument, tuning, max_fret, capo, params, cache_dir) -> list[NoteEvent]` | writes audio to a temp 22.05 kHz WAV for `predict` (S3 method); caches `model_output` as `.npz` (loaded with `allow_pickle=False`), key = SHA-256(audio) + basic-pitch model hash + lock hash; frequency range derived from tuning (D-005) |
| `a2rs.clean.run` | `(events, instrument, tuning, max_fret, capo, auto_tuning) -> CleanResult(events, tuning, dropped, dropped_fraction)` | order: merge → min-duration → octave suppression → range (D-007) |
| `a2rs.beats.grid` | `(audio, sr, bpm=None, first_beat=None, ts=(4,4)) -> BeatGrid` | D-006; raises `BeatGridError` |
| `a2rs.chords.group` | `(events, window=0.030, strum_max=0.080) -> list[list[NoteEvent]]` | D-009b |
| `a2rs.fretmap.solve` | `(groups, tuning, max_fret, capo=0, weights=DEFAULT_WEIGHTS) -> FretResult(groups, total_cost, dropped)` | D-008 |
| `a2rs.arrangement.build` | `(fretted, grid, tuning, capo, meta, song_length) -> ET.Element` | D-009 |
| `a2rs.validate.check` | `(xml: ET.Element) -> list[Issue]` | D-018; errors block packaging |
| `a2rs.sng.from_xml` | `(xml: ET.Element) -> construct Container` | D-016 |
| `a2rs.wwise.convert` | `(wav: Path, out_wem: Path, timeout_s: int = 600) -> Path` | D-019 |
| `a2rs.package.build` | `(project: Project, out_dir: Path, ids: BnkIds | None = None) -> Path` | D-010; `Project` = Meta + list of `ArrangementInput(xml, tone)` + main/preview WEM paths + volumes; `ids=None` draws fresh random IDs (D-010a) |
| `a2rs.package.xblock.create` / `manifest.create` / `hsan.create` / `graph.create` / `showlights.create` / `bnk.write(project, ids)` | project-level generators (declared so T-066/T-073/T-074 call them directly) | D-010 |
| `a2rs.verify.run` | `(psarc: Path, xml: Path | None) -> VerifyReport` | T-060..T-064, T-077 |
| `a2rs.cli.main` | `argv -> int` | D-011 |

Work directory layout (`--work`, default `./work/<slug>/`): `state.json` (stage, input hashes, params hash), `model_output.npz`,
`events_raw.json`, `notes.json`, `notes.mid`, `arrangement.xml`, `pianoroll.png`, `report.json`, `audio_padded.wav`.
`<slug>` = lowercase `[a-z0-9_]` of the title (else stem filename), max 40 chars, plus `-` + first 8 hex of the audio SHA-256.
`--out` default `./out`.

## D-003 Packaging library
Container and SNG binary layer: **0x0L/rocksmith @ d21b70b926fca00c7da1409e4ccd488fefac247d** (MIT, ~600 lines,
`construct` + `cryptography`), **vendored** into `a2rs/_vendor/rocksmith/` with its LICENSE (only the files that
`crypto.py`/`psarc.py`/`sng.py` import; imports rewritten to the vendored package path), not pip-installed.
Evidence: parses every real SNG/PSARC fixture and re-builds the **decrypted** SNG plaintext identically (S5, C-022); its
PSARC output is read identically by an independent implementation, psarcjs (S6, C-023). Byte identity of whole PSARCs or of
*encrypted* SNGs does **not** hold (S5 sizes differ: entry order, compression, padding) and is not claimed.
Patches (each in `PATCHES.md`): (1) `crypto.py` imports CFB from `cryptography.hazmat.decrepit.ciphers.modes` with fallback;
(2) vendored-import path rewrites (mechanical). Any behaviour change needs an oracle test first (R1).
Rocksmith2014.NET is used as (a) source to port (D-016, D-010, D-019) and (b) the program run once to generate oracles (D-020).
Rejected: RSTK (Windows GUI, Wwise 2013, C-016); Rocksmith2014.NET as a runtime dependency (dropped in v3).

## D-004 Python environment
CPython 3.11; direct dependencies declared in `pyproject.toml` (S-004), locks compiled with `uv pip compile` per OS
(`requirements-{linux,win,mac}.lock`, hashes), plus `requirements-dev.lock`, `requirements-bench.lock`; `setuptools<81` pinned
(C-011, C-012). Runtime direct deps: basic-pitch, librosa, soundfile, numpy, scipy, construct, cryptography, pillow,
pyloudnorm, matplotlib, defusedxml, mido (or pretty_midi). macOS note: basic-pitch on Darwin + Python 3.11 resolves to
CoreML, not TensorFlow (R-116); S-004 records the backend per OS and G-001 numbers are valid only for the Linux + TensorFlow
lock. Python 3.11 reaches end of life in 2027-10: exit route = ONNX backend spike (out of scope for v1, noted in README).

## D-005 Transcription parameters (initial; tuned only on the GuitarSet tuning set in S-010)
| | guitar | bass |
|---|---|---|
| frequency range | derived: lowest open string − 2 semitones … (open string + max_fret) + 2 semitones | same rule |
| onset_threshold | 0.5 | 0.5 |
| frame_threshold | 0.3 | 0.3 |
| minimum_note_length (ms) | 58 | 80 |
`melodia_trick=True`, `multiple_pitch_bends=True`, `midi_tempo` unused. Frequency range is computed at runtime from the tuning,
`--max-fret` and `--capo`, so detections above the playable range never reach the mapper.
**Tuning grid (S-010)**: onset_threshold ∈ {0.4, 0.5, 0.6} × frame_threshold ∈ {0.2, 0.3, 0.4} × minimum_note_length ∈
{40, 58, 80} ms = 27 configs, guitar only; objective = micro-F1 on the GuitarSet tuning set (D-012), tie-break = smallest
total relative deviation from the defaults. Bass keeps the D-005 bass defaults (no bass tuning set). Inference runs once per
file and the grid re-thresholds the cached `model_output` (D-012).
`a2rs/params.json` is created in S-003 with the defaults above and an empty `tuning_log`, so S-011/S-012 can use it before S-010;
S-010 is its only writer. **Any change to `params.json` after G-001 invalidates G-001** (re-run S-010 and ask the human again).

## D-006 Beat grid (revised in S-001 from spike S10)
1. `librosa.beat.beat_track(hop_length=256)` → raw beats. With `--bpm`: the tempo is **forced** (`start_bpm=bpm`, `tightness` high)
   and the grid is built from it (A-009: `--bpm` always overrides detection; it is not only a fallback).
2. Onsets: `librosa.onset.onset_detect(hop_length=128, backtrack=False)`.
3. Snap every raw beat to the nearest onset within ±40 ms (ties → earlier onset), else keep it.
4. Fill gaps longer than 1.5 × median inter-beat interval (IBI) by linear interpolation between neighbours, then snap.
5. Extrapolate at both ends with the local IBI (median of the first/last 4 intervals) until the signal edges, snapping each.
6. Bar numbers from `--time-signature N/D` and the first downbeat (`--first-beat`, else the first beat). Beats are quarter-note
   beats for x/4 signatures; for x/8 signatures the beat unit is the dotted quarter when N ∈ {6, 9, 12}, else the eighth.
Evidence: T-017 (every beat within 20 ms) on steady and ±4 % drifting synthetic fixtures (C-031); a constant-tempo fit fails at ±2 % drift.
Unsteadiness warning (to stderr and `report.json`): local IBI (5-beat median) varying by more than 8 % across the song.
If fewer than 8 beats are detected: constant grid at `--bpm` starting at `--first-beat` (default: first detected onset) and running
to the audio end; without `--bpm` → `BeatGridError` (exit 3).

### D-006a Lead-in (new)
Rocksmith needs the COUNT phrase to precede the first note. Rule: let `t0` = first note onset and `bar` = the duration of one bar
at the local IBI. If `t0 < first_downbeat + bar`, the pipeline prepends `lead_in` = ceil-to-whole-beat(first_downbeat + bar − t0)
of silence to the audio before Wwise conversion; all event, beat and `--first-beat` times shift by `lead_in` (which is recorded
in `report.json`). With `--audio-wem` the audio cannot be padded: if `lead_in > 0` → `InputError` (exit 2) with the message
"first note too early: supply a WEM with ≥ X s lead-in or omit --audio-wem".

## D-007 Cleaning rules (order: merge → min duration → octave suppression → range)
- Merge same-pitch events whose gap < 30 ms.
- Drop events shorter than the instrument minimum (D-005).
- Bass octave suppression (provisional): drop event E if another event F with F.midi = E.midi − 12 overlaps ≥ 70 % of E's duration
  and E.velocity < F.velocity. S-012 first re-runs the S3 spike recording velocities and overlaps (R-132); if suppression does not
  raise bass T-023 F1, the rule is disabled and logged in DEVIATIONS.md.
- Range: playable range = tuning lowest open string … highest open string + max_fret (capo-adjusted). Notes outside: if `--auto-tuning`
  and the lowest out-of-range note is 1–2 semitones below the lowest open string → try `AUTO_TUNING_ORDER` and use the first
  tuning that makes all such notes playable; otherwise drop the note and count it.
- Dropped fraction is reported in `report.json` and printed prominently (D-013). It is a **warning above 1 %**; `RangeError`
  (exit 4) only above 10 %, or above 1 % with `--strict`.

## D-008 Fret mapping (Viterbi)
Definitions: a chord group is the notes of one cluster (D-009b). `fretted` = notes with fret ≥ 1 (and, under a capo, notes with
fret > capo). A **capo'd open string is written as fret 0** (Rocksmith convention, `Midi.fs`: `if capo > 0 && fret = 0 then capo`);
its pitch is `tuning[string] + capo`. For all other notes pitch = `tuning[string] + fret`. Valid frets: `{0} ∪ [max(1,capo+1)... max_fret]`
where a fretted note must be above the capo.
States for a group: assignments of its notes to **distinct** strings; span = max(fretted) − min(fretted) ≤ `max_span` (guitar 4, bass 4);
open (fret 0) strings are excluded from span, `mean_fret` and the centroid. Cost of a state:
`w_pos·mean_fret + w_span·span + w_open·(−open_count)` (mean_fret over fretted notes, 0 if none);
transition cost: `w_move·|centroid_t − centroid_{t−1}| + w_str·string_jumps`, where centroid = mean fret of fretted notes
(carried from the previous group if the current group has none) and `string_jumps` = |mean string index_t − mean string index_{t−1}| rounded to integer.
`DEFAULT_WEIGHTS = {w_pos: 0.2, w_span: 1.0, w_open: 0.3, w_move: 1.0, w_str: 0.2}`; S-010 only **reports** string/fret agreement; it does not change weights (CR-038).
If a group has no feasible state → drop the highest-pitched note and retry; count drops. State cap per group: 2000 states ordered by
state cost then lexicographic assignment (ties deterministic); the cap is lifted to 10000 if T-013 needs it.
Guarantees: pitch correct for every note (T-010), no two notes of a chord on one string (T-011), span ≤ max_span (T-012),
capo semantics (T-015).

## D-009 Arrangement construction
- `ebeats` from D-006 after the lead-in shift; measure numbers on downbeats.
- **Metadata** (`Meta`): arrangement name `Lead` (guitar) / `Bass`; default key/IDs in D-010a. `arrangementProperties` are derived from content:
  `bends`, `slides`, `hammerOn`, `pullOff`, `openChords`, `doubleStops` set from the notes; `pathLead`/`pathBass` from the instrument;
  `bassPick` 0 (fingered); everything the XSD lists that is not derivable = 0; `represent` 1; `bonusArr` 0. `routeMask` = 1 (lead) / 4 (bass),
  `capo`, `centOffset` 0, tuning offsets relative to standard (per string), `songLength` = audio length incl. lead-in.
- **Anchors**: one anchor per phrase iteration start, plus a new anchor whenever a note or chord falls outside the current window.
  New anchor at that note's time; `fret` = min fretted fret among notes in `[t, t + 1 beat]` (≥ 1); **`width = max(4, span + 1)`** where span
  is the largest chord/run span within the window (so a span-4 chord gets width 5). Open strings do not need coverage.
- **Chords**: chordTemplates deduplicated by (string, fret) tuple; handShapes span the chord duration (min 1 beat).
- **Phrases and sections (layout fixed in R-109)**: `COUNT` phrase at the first beat; `default` phrase iterations from the downbeat at or
  before the first note, one per `iter = max(8 bars, ceil(total_bars / 90))`; `END` at `min(last_note_end + 1 beat, last ebeat)`, always
  < `songLength`. COUNT must contain no notes (guaranteed by D-006a). One `riff` section per 16 bars from the first note, `noguitar`
  sections for bars with no notes (a `noguitar` bar inside a `riff` block splits it); section names are limited to
  `{noguitar, riff}` (both occur in the reference fixtures).
- **Difficulty (D-017)**: flat DD — exactly one level (difficulty 0) holding every note.
- **Bends**: if |bend| ≥ 50 cents sustained ≥ 60 ms → `bendValues` (`step` in semitones rounded to 0.5, `time`), `note@bend` = ceil(max step); else ignored.
  Encoding follows `tests/schema/instrumental.xsd`.
- `lastConversionDateTime` = the provenance timestamp (excluded from determinism checks, T-071).

### D-009a Default tones (R-111)
The gear lists of the project tones named `guitar` (Orange AD50 amp, Orange PPC212OB cab, Studio EQ rack, spring reverb) and the bass tone
in `tests/fixtures/rsnet/integration_project.json` (Bass_Amp_CH350B and its cab) are copied verbatim into
`a2rs/_vendor/res/default_tone_{guitar,bass}.json` (keys and knob values unchanged, so every key exists in the base game as in the reference).
Tone key = `<dlc_key lower>_<guitar|bass>`; a single tone is used for the arrangement (`Tone_A`). The guitar default is the fixture's
(crunchy) tone, not "clean"; D-009a says so explicitly and G-002 lets the human judge. T-074 covers the tone.

### D-009b Chord grouping (R-126)
Cluster onsets in time order. A cluster starts at the first onset and **chains**: the next onset joins if its gap to the previous
cluster onset is ≤ `window` (30 ms; the boundary is inclusive). Strum extension: the cluster also accepts onsets up to `strum_max`
(80 ms) after its first onset when pitches are strictly monotone (ascending or descending) across successive onsets and each gap ≤ 40 ms.
`report.json` records group-size histogram; GuitarSet "chord recall" is a report-only benchmark metric.

## D-010 Package pipeline (pure Python, `a2rs.package`)
validate XML (D-018; errors → `ValidationError` exit 10) → `sng.from_xml` → vendored `Song.build` → WEM main + preview
(D-019, or `--audio-wem`/`--audio-wem-preview`) → generate: 2 BNKs (port of SoundBank.fs, 344+68 F# lines), per-arrangement manifest JSON + HSAN
(Manifest/AttributesCreation.fs + Techniques.fs + Tone/ToneDescriptors/Attributes, ≈ 1 479 lines), XBlock (109), aggregate graph (220), showlights XML
(165), `appid.appid`, `toolkit.version`, the two static `rsenumerable_*.flat` resources, album art DDS DXT1 at 64/128/256 px via Pillow (C-025)
→ vendored `PSARC(crypto=True).build_stream` with **raw** SNG bytes (it encrypts them itself; pre-encrypting double-encrypts, S5)
→ atomic write `out/<song>_p.psarc`.
Entry names and layout follow the PC package listing recorded in S5/S-005 (C-002, T-061): the generated oracle package (D-020) is the
authority; vocals/lyrics entries are not produced. `songs/arr/<key>_<arr>.xml` is omitted; **`songs/arr/<key>_showlights.xml` is kept**.
Expected listing per instrument: `tests/expected/psarc_entries_{guitar,bass}.json`, built from the oracle package in S-005 (one arrangement + showlights).
Preview audio: 28 s excerpt starting at `--preview-start` (default: 25 % of the song length, clamped so the excerpt fits), 0.5 s fade in/out,
converted by Wwise to a second WEM with its own file ID. Without Wwise: `--audio-wem-preview PATH`, else the main WEM is reused for the preview (warning).
Album art: `--art` PNG, any size ≥ 256 px, centre-cropped to a square and resized with Lanczos; without `--art` a generated 256 px placeholder
(solid colour from the DLC key hash with the title text) is used.
Exit codes: see D-011.

### D-010a DLC key and IDs (R-108, R-135, R-143)
- DLC key = `"A2R"` + alnum(artist)[:5] + alnum(title)[:5] (upper-cased, padded with `X`) + first 8 hex chars of the audio SHA-256; length 5–30; matches `[A-Za-z0-9]{5,30}`.
  `--dlc-key` overrides (validated by the same rule, D-018 E013). Re-exporting a trimmed/resampled stem gives a different key; documented.
- PersistentID = `uuid4()`; MasterID, BNK IDs (soundbank, sound, parent bus, action) and the WEM file IDs come from `secrets.randbits`. They are
  **never seeded** (`--seed` affects the transcription/benchmark stages only). Packages are therefore intentionally non-reproducible;
  `ids: BnkIds | None` lets T-066 inject the oracle's IDs.
- Main and preview WEM have distinct file IDs (T-077).

## D-011 CLI
```
a2rs [build] STEM --instrument {guitar,bass} [--tuning E|Eb|D|DropD|m1,m2,...] [--capo 0] [--max-fret 24]
     [--bpm N] [--first-beat SEC] [--time-signature 4/4] [--auto-tuning] [--strict] [--force]
     [--artist A --title T --album B --year Y --art PNG] [--dlc-key KEY] [--preview-start SEC]
     [--audio-wem PATH --audio-length SEC [--audio-wem-preview PATH]] [--wwise-timeout 600]
     [--review] [--resume-from {transcribe,xml}] [--out DIR] [--work DIR] [--seed 0]
a2rs verify PSARC [--xml XML]
```
`a2rs STEM …` is an alias of `a2rs build STEM …`. Defaults: `--max-fret 24`, `--tuning E`, title/artist from the filename, album `a2rs`, year = current year.
`--seed` governs transcription/benchmark randomness only. `--audio-length` is required with `--audio-wem` (the WEM duration is not parsed).
Exit codes (single table, final): 0 ok · 1 unexpected error · 2 bad input (`InputError`) · 3 beat grid failure · 4 range failure · 5 no notes ·
7 quality proxy hard-fail · 10 arrangement validation error · 11 Wwise not found · 12 Wwise failed/timed out · 13 package build failed · 14 verify failed.
(Code 6 is retired; there is no "6 carries 10–13".)

## D-012 Offline accuracy benchmark (development only; datasets verified in S-001 spike S8 and S-002 spike S11)
Honesty rule: basic-pitch was trained on ~90 % of GuitarSet, split at random by track (C-033). GuitarSet numbers are
therefore **never** presented as held-out accuracy.
- Guitar, tuning set: **GuitarSet v1.1.0** (Zenodo 3371780, CC BY 4.0), `audio_mono-mic.zip` + `annotation.zip`
  (md5s in S8 README), all players 00-05 minus the two mis-timed excerpts `04_BN3-154-E_comp`, `04_Jazz1-200-B_comp`
  (358 excerpts). Used for parameter tuning and for the **in-training upper bound** reported beside the held-out value.
  Parameters tuned on data that is partly in the model's training set can only be thresholds (D-005), never weights.
- Guitar, held-out: **EGSet12** (Zenodo 11406378, CC BY 4.0, C-034/C-035): 12 electric-guitar pieces, 1567 notes,
  ~6 min. One player, one guitar, amp + microphone. Each piece gets an onset-alignment check (onset-envelope
  cross-correlation against the labels); a piece with |offset| > 50 ms is excluded and listed in `results/benchmark.json`.
  Labels: union of the six per-string `note_midi` annotations. md5 of all 12 wavs and jams checked against the Zenodo API.
  Pre-registered use: the EGSet12 evaluation is run only through `scripts/benchmark.py --final`, which writes the run
  count to `results/final_runs.json`; no parameter choice may read EGSet12 metrics (T-040 checks the tuning log);
  every run is disclosed at G-001. If G-001 returns `iterate`, EGSet12 is *not* replaced: the next result is reported
  as "second look" (run count 2) and G-001 is told so. A new clean set is accepted only if the human supplies one.
- Statistic: micro-averaged note F1 computed from **summed** `mir_eval.transcription.match_notes` counts (not an average of per-track F1),
  plus a 95 % bootstrap CI (resample pieces, 10 000 draws, seed 0). With 12 pieces the CI is wide; G-001 decides on the point estimate and
  the CI together (GATES.md), and A-004 is a target only.
- Bass: **Slakh2100-redux** (Zenodo 4599666, CC BY 4.0) **test split**; every source with `inst_class == "Bass"` and `audio_rendered: true`;
  reference notes from that source's MIDI; a track without such a source is *excluded and listed* (not a silent skip); T-042 compares
  processed + excluded to the 151 test tracks. Download is one 104.3 GB tarball (stream-extract `test/*/metadata.yaml`, bass stems and MIDI;
  requires ~15 GB free disk after extraction). If the host cannot fetch it, bass evidence = BabySlakh is **not** accepted as a substitute;
  S-010 reports bass as "not measured" and G-001 decides (R4–R6 apply per instrument). Slakh test tracks are not in basic-pitch's training tracks (C-033),
  though synthesis patches overlap. Evaluation only; bass uses the D-005 bass defaults. Results are labelled "synthetic bass" (R-006); there is no
  real-instrument bass evidence, and SC-4 for bass rests on this plus G-002 play-testing (stated in the README).
- Metric: `precision_recall_f1_overlap` semantics via `match_notes`, onset tolerance 50 ms, pitch tolerance 50 cents, `offset_ratio=None`.
- Report-only: string/fret agreement (GuitarSet and EGSet12 labels); beat accuracy of D-006 (fraction within 20 ms / 70 ms) on GuitarSet
  beat annotations and EGSet12 `tempo` where it is one BPM; chord recall (D-009b).
- Target (A-004): F1 ≥ 0.70 per instrument on the held-out value (EGSet12 guitar, Slakh bass), recorded at G-001, not frozen.
  R4–R6 apply per instrument; the overall status is the worse of the two.
- Compute budget: 10 h **wall-clock on a 4-core x86-64 CPU, 16 GB RAM, no GPU**, excluding the Slakh download. Cached inference:
  basic-pitch `model_output` is cached per file in `work/bench/` (key: audio SHA + model hash + lock hash) so the tuning grid reruns only the
  post-processing. `results/benchmark.json` logs wall-clock per phase. If over budget: reduce the grid to 12 configs (log), never subsample the held-out sets.
- Attribution (licence condition): cite Xi et al. 2018 (GuitarSet, ISMIR 2018), Manilow et al. 2019 (Slakh, WASPAA 2019) and Pedroza et al. 2024
  (EGSet12, DAFx 2024) using `research/CITATIONS.md` (dataset DOIs are verified; paper DOIs are completed in S-032), in README and in `results/benchmark.json`.
- `results/datasets.sha256` covers every dataset file used (including the extracted Slakh subset). Benchmark dependencies (`mir_eval`, `jams`,
  `pyyaml`, `soundfile`, `librosa`) live in `requirements-bench.lock` (S-004).
- G-001 plot spec: 5 piano-rolls per instrument, chosen with `random.Random(0)`, each showing reference (blue) and estimate (orange).

## D-013 Runtime quality proxies (no ground truth at runtime)
Computed per song, written to `report.json`; note density = notes / (last offset − first onset):
- note density (notes/s): warn if > 12 (guitar) / > 8 (bass); hard-fail if > 25.
- fraction of events with velocity < 0.2: warn if > 0.3.
- dropped-note fraction from D-007/D-008: warn above 0.01, printed in the summary line.
Warn → message + continue. Hard-fail → `QualityError` (exit 7) unless `--force`. With `--review` the tool stops after writing `notes.mid`
(tempo map = the D-006 grid), `arrangement.xml`, `pianoroll.png`. Resume (S-019): `--resume-from transcribe` re-runs every stage after
transcription using the cached `model_output`/`events_raw.json` (changed audio hash or params hash → cache ignored, stages re-run);
`--resume-from xml` reads `work/<slug>/arrangement.xml` (user-edited; parsed with defusedxml, validated by D-018) and continues from SNG conversion.

## D-014 Provenance and determinism
Every `notes.json`, `report.json` and benchmark result embeds: git commit, `requirements-<os>.lock` SHA-256, seed, all CLI parameters,
UTC timestamp, hostname-free hardware string (`platform.machine()`, CPU count), `OMP_NUM_THREADS`, basic-pitch version and backend (TensorFlow or CoreML),
and the vendored pyrocksmith commit (read from `a2rs/_vendor/rocksmith/VENDORED.md`, created in S-020; before that the field is `"unvendored"`).
Determinism scope: `notes.json` and `arrangement.xml` are byte-identical across runs on the same OS (T-071, excluding timestamps and `lastConversionDateTime`).
**Package bytes are intentionally not deterministic** (D-010a IDs); T-051/T-071 compare package *content* with ID fields masked.

## D-015 Wwise in CI and fixtures
CI (Linux, no Wwise) uses `--audio-wem PATH --audio-length SEC`. The CI WEM fixture is `BWV0573_wwise.wem` (Rocksmith2014.NET MIT test suite, sha256 91746e9c…).
The matching *chart* is produced from the matching audio: T-025 transcribes `BWV0573_wave.wav` (same recording) with the full pipeline, so
T-063 (song length) and the G-002 sync check are meaningful. Real Wwise conversion is verified only on a human-provided host (S-023, G-002).
If Wwise conversion fails on every available host → `--audio-wem` becomes the documented workflow and SC-1 is downgraded — human decision.

## D-016 SNG conversion (port) and oracle
Port Rocksmith2014.NET `src/Rocksmith2014.Conversion/` (XmlToSng, XmlToSngNote, XmlToSngLevel, ConvertInstrumental, AccuData, NoteFlagFunctions,
Utils — 1 118 F# lines at b87c9a3) **plus the instrumental XML reader types it consumes** (≈ 400 lines of the Rocksmith2014.XML reader, counted in C-027)
into `a2rs/sng/`. Vocals conversion is out of scope. Port function by function; F# function names go in the docstrings.
SNG section order for the port: beats → phrases → chords → chordNotes → vertices → anchorExtensions → fingerprints → notes → phraseIterations →
phraseExtra → newLinkedDifficulties → events → tones → dnas → sections → levels → metadata (S-021 runs T-067 after each section by comparing that
section of the converted vs oracle container; the whole-song T-067 remains the done-when).
**Oracle (T-067)**: for each oracle XML (D-020) `from_xml(xml)` must equal `Song.parse` of the oracle SNG generated by Rocksmith2014.NET from the same XML,
field by field, **excluding** (i) `metadata.lastConversionDateTime` and (ii) `Note.hash` (F#'s structural `hash`, R-102; Python uses CRC32 of the packed note
fields; a separate test checks hashes are unique per level). Floats are compared after float32 packing. Any further exclusion needs an entry in
`tests/oracle/volatile_fields.json` (written by S-005 from the two-run diff) with the F# source line that justifies it.

## D-017 Phrases and flat DD
Python-generated as in D-009. Rocksmith2014.NET's PhraseGenerator and DD generator are not ported in v1 (scope). Flat-DD packages are expected to load
(C-028, unverified → G-002). Porting the DD generator is a v2 candidate.

## D-018 Arrangement validator (`a2rs.validate.check`)
Errors (block packaging; codes are stable): E001 NoteOutsideAnchor · E002 MissingChordTemplate · E003 ChordStringReuse · E004 FretOutOfRange ·
E005 TimeNotMonotonic · E006 MissingCountOrEndPhrase · E007 IterationWithoutPhrase · E008 SectionOrPhraseOutsideSong · E009 EbeatsNotIncreasing ·
E010 FirstPhraseNotEmpty (a note before the first non-COUNT iteration) · E011 NoteAfterSongEnd · E012 MoreThan100PhraseIterations · E013 BadDlcKey.
Warnings (logged): W001 SustainOverlapsNextOnString · W002 AnchorWidthOver7 · W003 NotesBeforeFirstBeat.
The Rocksmith2014.NET fixtures `instrumental.xml`, `arr_lead_RS2.xml`, `arr_bass_RS2.xml` must produce zero errors (T-026).

## D-019 Wwise driver
Port of Rocksmith2014.NET `Rocksmith2014.Audio/Wwise/Wwise.fs` + `WwiseFinder.fs` (216 lines): locate WwiseConsole (supported years = those verified in S-023;
initially 2019/2021/2022/2023 from the ported finder; Windows `WWISEROOT`/Program Files, macOS /Applications/Audiokinetic, Linux via Wine prefix; `WWISEROOT` is
also the test hook for a fake console). With several versions installed: the newest supported. Extract the matching MIT template project (`wwise20XX.zip` vendored into
`a2rs/_vendor/wwise_templates/`); copy input WAV to `Originals/SFX/Audio.wav`; run `WwiseConsole generate-soundbank Template.wproj --platform Windows --language
"English(US)" --no-decode --quiet` with an argument list (never a shell string), **600 s timeout** (`--wwise-timeout`) → `WwiseFailed` (exit 12); copy the WEM from
`.cache/Windows/SFX`; **fix the header** as `Wwise.fs` `fixHeader` does (write `3u` at byte offset 40; T-076 checks `RIFF/WAVE`, 48 kHz, 2 channels, `u32@40 == 3`).
Input WAV: 48 kHz 16-bit stereo (resampled with soundfile/resampy). Audio is **not** normalised; as in `Volume.fs` the song/preview volume written to the BNK/manifest is
`round(−16 − L, 1)` where L is the BS.1770 integrated loudness (0.0 if L is −∞), computed with pyloudnorm and cross-checked against the upstream known value
(T-069: `BWV0573_wave.wav`, `-0.2`, also for the ogg/flac variants).
Newer Wwise (2024+): not supported until a template is created and verified per R10 (a template made for a newer major has no oracle and contains Audiokinetic
factory `.wwu` files → THIRD_PARTY.md). T-050's message names the verified versions and the installation steps.

## D-020 Oracle generation (development-only .NET; step S-005)
Purpose: exact reference outputs from the real F# code on *our* inputs, so no oracle relies on a mismatched fixture pair (R-101, R-134).
Inputs: (1) oracle XMLs: the Rocksmith2014.NET fixtures `instrumental.xml`, `arr_lead_RS2.xml`, `arr_bass_RS2.xml` and the hand-built flat-DD
files from `tests/fixtures/make_oracle_xml.py` (seed 0; independent of the a2rs pipeline; covers chords, handShapes, bends, slides, hammer-ons,
anchors with width 5, capo 2, 4-string bass, single level, 100+ phrase iterations avoided); (2) a project JSON per case with fixed metadata and the fixture WEM `BWV0573_wwise.wem`.
Tooling: `tools/gen_oracles/` (an F# script + README) built against Rocksmith2014.NET @ b87c9a3 with the .NET SDK version in its `global.json`; installed only in a
disposable directory, never in `requirements*.lock`, never in product CI. Outputs (committed under `tests/oracle/`, with `LICENSE-Rocksmith2014.NET` and `ORACLE_MANIFEST.sha256`):
`sng/<case>.sng` (plaintext), `package/<case>/` (unpacked entries of the built `_p.psarc`), `ids.json` (random IDs parsed from the output), `volatile_fields.json`
(from running the generator twice and diffing), `GENERATOR.md` (.NET SDK version, commit, generator hash, command log).
If no machine can run the generator, S-005 ends BLOCKED(human) with the script and README; the fallback is option (b) of the G-000 re-decision (structural oracles).

## D-021 Security hardening (R-128)
`defusedxml` for every XML parse of user-supplied files (`--resume-from xml`, verify); `np.load(..., allow_pickle=False)`; no `pickle`; `verify` caps each decompressed
PSARC entry at 512 MB; Wwise runs with an argument list and a timeout; metadata sanitised (T-053); the work directory is created with mode 0700. Cryptography
deprecation filter is scoped to the vendored `crypto.py` import only (R-140): `-W error::cryptography.utils.CryptographyDeprecationWarning` for that module's
import, not for the whole suite. `pip-audit` runs as a CI job with network (T-054), waivers recorded in `SECURITY.md`.

## D-022 Licensing (R-127)
`THIRD_PARTY.md` lists every vendored or copied asset with origin and licence: pyrocksmith (MIT), Rocksmith2014.NET ports and fixtures (MIT), `rsenumerable_*.flat`
(Ubisoft-format resource copied from Rocksmith2014.NET, redistribution rights unverified → flagged for the human), `wwise20XX.zip` (MIT project files; embedded
Audiokinetic factory `.wwu` files, status unverified → flagged), `BWV0573_*` recording (no stated provenance; used as a test fixture only, flagged), Ubisoft AES
keys in `crypto.py` (public in pyrocksmith). Notices ship inside the wheel (`a2rs/sng/`, `a2rs/package/`, `a2rs/_vendor/*/LICENSE*`). Repo licence: Apache-2.0
(matches the `LICENSE` on the v2 branch; A-019, to be confirmed at G-000).

## Decision rules for the implementer (if → then)
| # | If | Then |
|---|---|---|
| R1 | A vendored-library behaviour looks wrong | Write an oracle test from a generated oracle (D-020) that shows it first; only then patch, and log in PATCHES.md + DEVIATIONS.md |
| R2 | D-018 validator reports an error on generated XML | Fix the generator; never downgrade a validator error to a warning |
| R3 | T-060..T-069 pass but G-002 in-game load fails | The **human** builds the same arrangement in DLC Builder (GUI) and sends the package; the agent unpacks both with the vendored reader, diffs entry by entry, fixes the differing generator, re-runs G-002 (max 3 fix rounds, then BLOCKED) |
| R4 | Held-out (EGSet12 / Slakh bass) F1 < 0.50 | G-001 decision: stop, or evaluate an alternative model (research spike) |
| R5 | 0.50 ≤ F1 < 0.70 | G-001 decision: ship with documented accuracy, or iterate |
| R6 | F1 ≥ 0.70 | Record at G-001; proceed |
| R7 | Dependency CVE (pip-audit) high/critical in a runtime dep | Upgrade within lock if compatible; else record a waiver in SECURITY.md and escalate |
| R8 | Any frozen test believed wrong | Do not edit; write BLOCKED.md with evidence (Test Challenge Rule, PROTOCOL.md) |
| R9 | T-067 (SNG oracle) fails | Bisect by SNG section; fix the port against the F# source; never edit an oracle file; if the oracle itself looks wrong regenerate it (D-020) and log in DEVIATIONS.md |
| R10 | Required Wwise year is unobtainable | Create a template for the available major, run T-076 on it on a human host, record in S-023 and THIRD_PARTY.md; otherwise BLOCKED(human) |
| R11 | G-001 is needed again after `params.json` changes | Re-run S-010 and ask the human again (G-001 is invalidated by any change) |
| Default | Anything else | Most reversible option not expanding scope; log in DEVIATIONS.md; halt instead if it touches frozen tests, security, data integrity, a public interface or integrity |
