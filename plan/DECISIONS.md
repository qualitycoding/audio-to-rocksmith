# Decisions, interfaces and decision rules (v3.7; precedence: D-029 > D-028 > D-027 > D-026 > D-025 > D-024 > D-023 > earlier text)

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
from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path
from typing import Literal
import numpy as np
import xml.etree.ElementTree as ET
Tuning = tuple[int, ...]   # MIDI number of each open string, index 0 = lowest string
TUNINGS = {                # named tunings accepted by --tuning (a list of ints is also accepted)
  "guitar": {"E": (40,45,50,55,59,64), "Eb": (39,44,49,54,58,63), "D": (38,43,48,53,57,62), "DropD": (38,45,50,55,59,64)},
  "bass":   {"E": (28,33,38,43),       "Eb": (27,32,37,42),       "D": (26,31,36,41),       "DropD": (26,33,38,43)},
}
AUTO_TUNING_ORDER = ["E", "DropD", "Eb", "D"]   # candidates tried in this order by --auto-tuning (D-007)

@dataclass(frozen=True)
class NoteEvent:
    onset: float; offset: float; midi: int; velocity: float      # s, s (> onset), 0..127, 0..1
    bend_cents: tuple[float, ...] = ()   # pitch deviation from the note's nominal pitch in cents, one sample per basic-pitch frame
                                         # (hop 256/22050 s ≈ 11.6 ms) starting at onset; may be empty; merged events keep the earlier event's track extended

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
class BankIds:  soundbank_id: int; file_id: int; sound_id: int; parent_bus_id: int; action_id: int   # one bank, 0 <= id < 2**31
@dataclass(frozen=True)
class BnkIds:   main: BankIds; preview: BankIds   # a package has two banks (D-010a); ids.json = {"main": {...}, "preview": {...}}
@dataclass(frozen=True)
class CleanResult:  events: list[NoteEvent]; tuning: Tuning; dropped: int; dropped_fraction: float; warnings: list[str]
@dataclass(frozen=True)
class FretResult:   groups: list[list[FretNote]]; total_cost: float; dropped: int; warnings: list[str]
@dataclass(frozen=True)
class ArrangementInput:
    xml: Path; tone: Path                       # tone = full tone object JSON (D-023 7, 20)
    persistent_id: str; master_id: int; route_mask: int   # route_mask 1 guitar / 4 bass; ids are caller-supplied (D-024 4)
    scroll_speed: float = 1.3; priority: int = 0; bass_picked: bool = False; tuning_pitch: float = 440.0
@dataclass(frozen=True)
class Meta:
    artist: str; title: str; album: str; year: int; dlc_key: str; art: Path | None
    preview_start: float; arrangement_name: str   # "Lead" (guitar) | "Bass"
    version: str = "1"; artist_sort: str = ""; title_sort: str = ""; album_sort: str = ""   # "" = the plain value (D-025 item 14)
    builder_version: str = "a2rs <version>"; author: str = "a2rs"; app_id: int = 248750
@dataclass(frozen=True)
class Project:
    meta: Meta; arrangements: list[ArrangementInput]; wem_main: Path; wem_preview: Path
    volume_main: float; volume_preview: float   # D-019; volume_preview = volume_main when there is no preview WAV
@dataclass(frozen=True)
class ParsedXml:   # D-028 item 13: chart time, grid.lead_in = 0.0
    groups: list[list[FretNote]]; grid: BeatGrid; song_length: float; tuning: Tuning; capo: int
@dataclass(frozen=True)
class LeadIn:   # D-006a result (offset_s = --audio-offset)
    pad_s: float; offset_s: float; dropped_early: int; grid: BeatGrid; events: list[NoteEvent]
@dataclass(frozen=True)
class TranscribeParams:   # a2rs/params.json, schema in plan/SCHEMAS.md; frequency range is NOT stored (derived, D-005)
    onset_threshold: float; frame_threshold: float; minimum_note_length_ms: float
    melodia_trick: bool = True; multiple_pitch_bends: bool = True
```
`bend_cents`: basic-pitch returns pitch bends in contour bins (3 bins per semitone, i.e. 33.3 cents/bin); S-012 verifies this
against the basic-pitch source and writes the finding to claims.json before using it.

Warnings: every stage result carries `warnings: list[str]`; the pipeline copies them into `report.json` and logs them on the `a2rs` logger and stderr. Tests assert the `warnings` field.
Internal helpers (modules or functions prefixed `_`, and comparison helpers now live in frozen `tests/helpers/`, D-023 item 1) are **not** public interfaces; adding them does not trigger the public-interface halt rule.
Fault injection: `pipeline.run(args: RunArgs, fault_hook: Callable[[str], None] | None = None)` calls the hook at each stage boundary (`"<stage>:start"`, `"<stage>:done"`; stage names in D-023 item 13); T-051 raises/kills from it.

Errors: `class A2RSError(Exception): exit_code: int`. Subclasses: `InputError`(2), `BeatGridError`(3), `RangeError`(4),
`NoNotesError`(5), `QualityError`(7), `ValidationError`(10), `WwiseNotFound`(11), `WwiseFailed`(12), `PackageError`(13),
`VerifyError`(14; raised when the verify stage fails or its input is unreadable). `cli.main` maps them to exit codes; library functions raise them and never call `sys.exit`.

| Function | Signature | Notes |
|---|---|---|
| `a2rs.audio.load` | `(path: Path) -> tuple[np.ndarray, int]` | mono float32 (channel mean), original SR; format by magic bytes (RIFF/WAVE, fLaC, OggS) *and* extension; raises `InputError` for other formats, > 20 min, silent (peak < 1e-4), 0-byte, truncated |
| `a2rs.transcribe.run` | `(audio, sr, instrument, tuning, max_fret, capo, params, cache_dir) -> list[NoteEvent]` | writes audio to a temp 22.05 kHz WAV for `predict` (S3 method); caches `model_output` as `.npz` (loaded with `allow_pickle=False`), key = SHA-256(audio) + basic-pitch model hash + lock hash; frequency range derived from tuning (D-005) |
| `a2rs.clean.run` | `(events, instrument, tuning, max_fret, capo, auto_tuning, params: TranscribeParams, strict: bool = False) -> CleanResult` | order: merge → min-duration (`params.minimum_note_length_ms`) → octave suppression → range (D-007) |
| `a2rs.beats.grid` | `(audio, sr, bpm=None, first_beat=None, ts=(4,4)) -> BeatGrid` | D-006; x/8 → `InputError`; resamples to 22.05 kHz internally; raises `BeatGridError`; `BeatGrid.lead_in` is 0 here |
| `a2rs.pipeline.apply_lead_in` | `(grid, events, audio_mode: Literal["wwise","wem"], audio_offset: float = 0.0, drop_early: bool = False) -> LeadIn` | D-006a; pure function (T-027) |
| `a2rs.chords.group` | `(events, window=0.030, strum_max=0.080, max_notes: int = 6) -> list[list[NoteEvent]]` | D-009b; the pipeline passes `len(tuning)` |
| `a2rs.fretmap.solve` | `(groups, tuning, max_fret, capo=0, weights=DEFAULT_WEIGHTS) -> FretResult` | D-008 |
| `a2rs.arrangement.build` | `(fretted: list[list[FretNote]], grid, tuning, capo, meta, song_length, max_fret=22, tone_key: str = "Tone_A") -> ET.Element` | D-009 |
| `a2rs.validate.check` | `(xml: ET.Element, max_fret: int = 22, capo: int = 0, dlc_key: str | None = None) -> list[Issue]` | D-018; errors block packaging; E004 uses `max_fret`/`capo`, E013 uses `dlc_key` (skipped when None) |
| `a2rs.sng.from_xml` | `(xml: ET.Element) -> construct Container` | D-016 |
| `a2rs.wwise.convert` | `(wav: Path, out_wem: Path, timeout_s: int = 600) -> Path` | D-019 |
| `a2rs.wwise.preview_excerpt` | `(wav: Path, start: float, out_wav: Path) -> Path` | 28 s excerpt with upstream's 2.5 s fade-in / 3.0 s fade-out (D-023 item 25) |
| `a2rs.package.build` | `(project: Project, out_dir: Path, ids: BnkIds | None = None) -> Path` | D-010; `None` ids are drawn fresh (D-028 item 18) |
| `xblock.create(project) -> str` · `manifest.create(project, arr: ArrangementInput) -> dict` · `hsan.create(project) -> dict` · `graph.create(project) -> str` · `showlights.create(xml, seed) -> str` · `bnk.write(project, ids: BnkIds, which: "main"|"preview") -> bytes` (all in `a2rs.package.*`) | project-level generators called directly by T-066/T-073/T-074 | D-010 |
| `a2rs.verify.run` | `(psarc: Path, xml: Path | None) -> VerifyReport` | T-060..T-064, T-077 |
| `a2rs.pipeline.run` | `(args: RunArgs, fault_hook=None) -> Path` | whole build; S-018 implements up to arrangement.xml, S-025 the rest |
| `a2rs.meta.sanitise` | `(s: str) -> str` | D-023 item 22 |
| `a2rs.meta.dlc_key` | `(artist: str, title: str, audio_sha256: str, override: str | None = None) -> str` | D-010a; raises `InputError` |
| `a2rs.package.ids.load_or_draw` | `(work_dir: Path, dlc_key: str, new_ids: bool = False) -> tuple[BnkIds, str, int]` | D-010a, `ids.json`; returns `(ids, persistent_id, master_id)`; `package.build(ids=None)` draws fresh and never reuses |
| `a2rs.arrangement.default_tone` | `(instrument: str, dlc_key: str) -> dict` | D-026 item 14 |
| `a2rs.arrangement.write_tone` | `(path: Path, tone: dict) -> None` | D-026 item 14 |
| `a2rs.arrangement.parse_arrangement` | `(xml: Path) -> ParsedXml` | D-027 item 4 (groups, grid, song_length, tuning, capo) |
| `a2rs.arrangement.parse_fretnotes` | `(xml: Path) -> list[FretNote]` | flattened `parse_arrangement(xml).groups` (D-026 item 3, D-027 item 4) |
| `a2rs.package.appid.create` | `() -> str` | D-026 item 14 |
| `a2rs.package.toolkit.create` | `(project: Project) -> str` | D-026 item 14 |
| `a2rs.package.volume.compute` | `(wav: Path) -> float` | D-019, D-024 item 9 |
| `a2rs.provenance.collect` | `(cli_args: dict) -> dict` | D-014 |
| `a2rs.params.load` | `(instrument: str) -> TranscribeParams` | reads `A2RS_PARAMS_PATH` if set (D-025 item 5), else `a2rs/params.json` |
| `a2rs.io.atomic_write` | `(path: Path, data: bytes) -> None` | temp file + `os.replace` (T-052) |
| `a2rs.cli.main` | `argv -> int` | D-011 |

Work directory layout (`--work`, default `./work/<slug>/`): `state.json` (stage, input hashes, params hash), `model_output.npz`,
`events_raw.json`, `notes.json`, `notes.mid`, `arrangement.xml`, `pianoroll.png`, `report.json`, `audio_padded.wav` (plus `ids.json`, `tone.json`, `main.wem`, `preview.wem`, `preview.wav`, `arrangement.regen.xml`; D-027 item 22).
`<slug>` = lowercase `[a-z0-9_]` of the title (else stem filename), max 40 chars, (no hash suffix, D-024 item 29).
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
pyloudnorm, matplotlib, defusedxml, mido. macOS note: basic-pitch on Darwin + Python 3.11 resolves to
CoreML, not TensorFlow (R-116); S-004 records the backend per OS and G-001 numbers are valid only for the Linux + TensorFlow
lock. Python 3.11 reaches end of life in 2027-10: exit route = ONNX backend spike (out of scope for v1, noted in README).

## D-005 Transcription parameters (initial; tuned only on the GuitarSet tuning set in S-010)
| | guitar | bass |
|---|---|---|
| frequency range | derived: lowest open string − 2 semitones … (open string + max_fret) + 2 semitones | same rule |
| onset_threshold | 0.5 | 0.5 |
| frame_threshold | 0.3 | 0.3 |
| minimum_note_length (ms) | 58 | 80 |
`melodia_trick=True`, `multiple_pitch_bends=True`, `midi_tempo` unused. `params.json` stores only the three tuned values (plan/SCHEMAS.md). Frequency range is computed at runtime from the tuning,
`--max-fret` and `--capo`, so detections above the playable range never reach the mapper.
**Tuning grid (S-010)**: onset_threshold ∈ {0.4, 0.5, 0.6} × frame_threshold ∈ {0.2, 0.3, 0.4} × minimum_note_length ∈
{40, 58, 80} ms = 27 configs, guitar only; objective = micro-F1 on the GuitarSet tuning set (D-012), tie-break = smallest
total relative deviation from the defaults. Bass keeps the D-005 bass defaults (no bass tuning set). Inference runs once per
file and the grid re-thresholds the cached `model_output` (D-012).
`a2rs/params.json` is created in S-003 with the defaults above and an empty `tuning_log`, so S-011/S-012 can use it before S-010;
S-010 is its only writer. **Any change to `params.json` after G-001 invalidates G-001** (re-run S-010 and ask the human again).

## D-006 Beat grid (revised in S-001 from spike S10)
0. Audio is resampled to 22.05 kHz mono before any beat step (the S10 spike's setting; hop lengths below are at this rate).
1. `librosa.beat.beat_track(hop_length=256)` → raw beats. **With `--bpm`** (A-009: it always overrides detection): no detection and no snapping; the grid is
   the constant grid `first_beat + k·60/bpm`, where `first_beat` = `--first-beat` or the first detected onset (`onset_detect`), extended over the whole audio (T-018: every IBI equals 60/bpm).
2. Onsets: `librosa.onset.onset_detect(hop_length=128, backtrack=False)`.
3. Snap every raw beat to the nearest onset within ±40 ms (ties → earlier onset), else keep it.
4. Fill gaps longer than 1.5 × median inter-beat interval (IBI) by linear interpolation between neighbours, then snap.
5. Extrapolate at both ends (detection path only; `--bpm` grids never extend backwards, D-027 item 12) with the local IBI (median of the first/last 4 intervals) until the signal edges, snapping each.
6. Bar numbers from `--time-signature N/D` and the first downbeat (`--first-beat`, else the first beat). Beats are quarter-note
   beats for x/4 signatures; x/8 signatures are rejected with `InputError` (D-023 item 18).
Evidence: T-017 (every beat within 20 ms) on steady and ±4 % drifting synthetic fixtures (C-031); a constant-tempo fit fails at ±2 % drift.
Unsteadiness warning (to stderr and `report.json`): local IBI (5-beat median) varying by more than 8 % across the song.
If fewer than 8 beats are detected: constant grid at `--bpm` starting at `--first-beat` (default: first detected onset) and running
to the audio end; without `--bpm` → `BeatGridError` (exit 3).

### D-006a Lead-in (rewritten in v3.2)
Rocksmith needs the `COUNT` phrase before the first note (E010). The grid is extended **backwards to the start of the audio** (step 5 with the local IBI), keeping the downbeat phase.
Let `bar` = one bar at the local IBI, `b0` = the first grid beat (in [0, IBI)), and `t0` = the first note onset. The **lead-in condition** holds when some downbeat `D`
satisfies `b0 + bar ≤ D ≤ t0` (COUNT then spans [b0, D) and the first default phrase starts at D).
- **Wwise path** (audio is converted by a2rs): if the condition fails, prepend silence `P` = the smallest **whole number of bars** that makes it hold; every event, beat and
  `--first-beat` time shifts by `P`; the grid is re-extended backwards over the padding with the same downbeat phase. `P` and the new first downbeat are written to `report.json`.
- **`--audio-wem` path** (audio cannot be padded): `P` must be 0. If the condition fails then: with `--audio-offset SEC` (the WEM has SEC extra silence at the start relative
  to the stem, so every chart time = stem time + SEC) the condition is re-evaluated after the shift; with `--drop-early-notes`, notes earlier than the earliest valid `t0`
  (the first downbeat ≥ b0 + bar) are dropped, counted in `dropped_early` and added to the dropped fraction (D-007/D-013 thresholds apply); otherwise `InputError` (exit 2) with the message
  "first note too early: pad the audio by ≥ X s and pass --audio-offset, or pass --drop-early-notes".
`pipeline.apply_lead_in` is a pure function of (grid, events, mode, offset, drop flag) so T-027 can test it without audio.

## D-007 Cleaning rules (order: merge → min duration → octave suppression → range)
- Merge same-pitch events whose gap < 30 ms.
- Drop events shorter than the instrument minimum (D-005).
- Bass octave suppression (provisional): drop event E if another event F with F.midi = E.midi − 12 overlaps ≥ 70 % of E's duration
  and E.velocity < F.velocity. S-012 first re-runs the S3 spike recording velocities and overlaps (R-132); if suppression lowers
  bass F1 by more than 0.02, S-012 writes BLOCKED.md (D-025 item 3; there is no DEVIATIONS route).
- Range: playable range = tuning lowest open string … highest open string + max_fret (capo-adjusted). Notes outside: if `--auto-tuning`
  and the lowest out-of-range note is 1–2 semitones below the lowest open string → try `AUTO_TUNING_ORDER` and use the first
  tuning that makes all such notes playable; otherwise drop the note and count it.
- Dropped fraction is reported in `report.json` and printed prominently (D-013). It is a **warning above 5 %**; `RangeError`
  (exit 4) only above 10 %, or above 1 % with `--strict` (integer rule on the post-min-duration count, D-024 item 1).

## D-008 Fret mapping (Viterbi)
Definitions: a chord group is the notes of one cluster (D-009b). `fretted` = notes with fret ≥ 1 (and, under a capo, notes with
fret > capo). A **capo'd open string is written as fret 0** (Rocksmith convention, `Midi.fs`: `if capo > 0 && fret = 0 then capo`);
its pitch is `tuning[string] + capo`. For all other notes pitch = `tuning[string] + fret`. Valid frets: `{0} ∪ [max(1,capo+1)... max_fret]`
where a fretted note must be above the capo.
States for a group: assignments of its notes to **distinct** strings; span = max(fretted) − min(fretted) ≤ `max_span` (guitar 4, bass 4);
open (fret 0) strings are excluded from span, `mean_fret` and the centroid. Cost of a state:
`w_pos·mean_fret + w_span·span + w_open·(−open_count)` (mean_fret over fretted notes, 0 if none);
transition cost: `w_move·|centroid_t − centroid_{t−1}| + w_str·string_jumps`, where centroid = mean fret of fretted notes (carried from the last earlier group that had
fretted notes; 0 before any) and `string_jumps` = |mean string index of **all** notes in group t − the same for group t−1| (a float, no rounding). The first group has transition cost 0.
`DEFAULT_WEIGHTS = {w_pos: 0.2, w_span: 1.0, w_open: 0.3, w_move: 1.0, w_str: 0.2}`; S-010 only **reports** string/fret agreement; it does not change weights (CR-038).
If a group has no feasible state → drop the highest-pitched note and retry; count drops. State cap per group: 2000 states ordered by
state cost then lexicographic assignment (ties deterministic); the cap is lifted to 10000 if T-013 needs it.
Guarantees: pitch correct for every note (T-010), no two notes of a chord on one string (T-011), span ≤ max_span (T-012),
capo semantics (T-015).

## D-009 Arrangement construction
- `ebeats` from D-006 after the lead-in shift; measure numbers on downbeats.
- **Metadata** (`Meta`): arrangement name `Lead` (guitar) / `Bass`; default key/IDs in D-010a. `arrangementProperties` (names exactly as in `tests/schema/instrumental.xsd`: there is no `hammerOn`, `pullOff` or `routeMask` there) are derived from content:
  `bends`, `slides`, `hopo`, `openChords`, `doubleStops` set from the notes; `pathLead`/`pathBass` from the instrument; `standardTuning` from the tuning;
  `bassPick` 0 (fingered); every other XSD attribute = 0; `represent` 1; `bonusArr` 0. `capo`, `centOffset` 0, tuning offsets relative to standard (per string), `songLength` = audio length incl. lead-in.
- **Anchors**: one anchor per phrase iteration start, plus a new anchor whenever a note or chord falls outside the current window.
  New anchor at that note's time; `fret` = min fretted fret among notes in `[t, t + 1 beat]` (≥ 1). At a phrase-iteration start that has no fretted note, **copy the active anchor** (as `EOFFixes.fixPhraseStartAnchors` does; COUNT and END are skipped); before the first note use fret 1, width 4. **`width = max(4, span + 1)`** where span
  is the largest chord/run span within the window (so a span-4 chord gets width 5). Open strings do not need coverage.
- **Chords**: chordTemplates deduplicated by (string, fret) tuple; handShapes span the chord duration (min 1 beat, **clamped to the next chord's time**); all notes of a chord get the same sustain (as `applyMinimum` equalises them).
- **Frets ≥ 23**: default `--max-fret` is 22; with `--max-fret 24`, notes on frets 23–24 get `ignore="1"` (as `BasicFixes.addIgnores`).
- **Package-oracle fixed point**: a2rs's XML satisfies the conditions under which `ArrangementImprover.applyMinimum` changes nothing (frets ≤ 22 or ignored, anchors at phrase starts, equal chord-note sustains, no empty phrase names) — see D-020.
- **Phrases and sections (layout fixed in R-109)**: `COUNT` phrase at the first beat; `default` phrase iterations from the downbeat at or
  before the first note, one per `iter = max(ceil(N / 90), min(8, floor(N / 4)))` bars, where N = bars from the first default-phrase downbeat to END (D-025 item 6); `END` at `min(last_note_end + 1 beat, last ebeat − 1 ms)`, always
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
cluster onset is ≤ `window` (30 ms; the boundary is inclusive); a chain is capped at `strum_max` total spread and at the number of strings (overflow starts a new cluster). Strum extension (only for clusters of at least three onsets, D-024 item 17): the cluster also accepts onsets up to `strum_max`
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
Expected listing per instrument: `tests/expected/psarc_entries_{guitar,bass}.json`, built from the oracle package in S-005 (one arrangement + showlights); the random WEM entry names `audio/windows/<digits>.wem` are normalised to `audio/windows/<fileid>.wem` before comparison (T-061).
Preview audio: 28 s excerpt starting at `--preview-start` (default: 25 % of the song length, clamped so the excerpt fits), 2.5 s fade-in / 3.0 s fade-out (D-023 item 25),
converted by Wwise to a second WEM with its own file ID. Without Wwise: `--audio-wem-preview PATH`, else the main WEM is reused for the preview (warning).
Album art: `--art` PNG, any size ≥ 256 px, centre-cropped to a square and resized with Lanczos; without `--art` a generated 256 px placeholder
(solid colour from the DLC key hash with the title text) is used.
Exit codes: see D-011.

### D-010a DLC key and IDs (R-108, R-135, R-143, R-210)
- DLC key = `"A2R"` + alnum(artist)[:5] + alnum(title)[:5] (ASCII-folded with NFKD then non-ASCII dropped, upper-cased, padded with `X`) + first 8 hex chars of the audio SHA-256;
  length 5–30; matches `[A-Za-z0-9]{5,30}`. `--dlc-key` overrides (same rule, E013). Re-exporting a trimmed/resampled stem gives a different key; documented.
- PersistentID = `uuid4()` upper-case hex; MasterID and every bank/WEM ID = `secrets.randbelow(2**31)` (upstream IDs are non-negative Int32). They are **never seeded**
  (`--seed` affects transcription/benchmark only). The IDs are stored in `work/<slug>/ids.json` and **reused** when the same DLC key is rebuilt in the same work directory
  (so player progress and in-game identity survive `--review` rebuilds); a different work directory or `--new-ids` draws fresh ones. The first build of a song is therefore
  non-reproducible; `ids: BnkIds | None` lets T-066 inject the oracle's IDs.
- Main and preview banks each have their own `BankIds` and WEM file IDs, all distinct (T-077).

## D-011 CLI
```
a2rs [build] STEM --instrument {guitar,bass} [--tuning E|Eb|D|DropD|m1,m2,...] [--capo 0] [--max-fret 22|24]
     [--bpm N] [--first-beat SEC] [--time-signature 4/4] [--auto-tuning] [--strict] [--force]
     [--artist A --title T --album B --year Y --art PNG] [--dlc-key KEY] [--preview-start SEC]
     [--events-json PATH]   # skips transcription; exclusive with --resume-from (D-024 item 2)
     [--audio-wem PATH [--audio-length SEC] [--audio-wem-preview PATH] [--audio-offset SEC] [--drop-early-notes]] [--wwise-timeout 600] [--new-ids]
     [--review] [--resume-from {transcribe,xml}] [--out DIR] [--work DIR] [--seed 0]
a2rs verify PSARC [--xml XML]
```
`a2rs STEM …` is an alias of `a2rs build STEM …`. Defaults: `--max-fret 22`, `--tuning E`, title from the filename stem, artist `Unknown`, album `a2rs` (D-028 item 22), year = current year.
`--seed` governs transcription/benchmark randomness only. With `--audio-wem` the duration is read from the WEM header (sample count ÷ rate); `--audio-length` is an optional cross-check (a difference > 0.5 s → `InputError`); `--events-json PATH` skips transcription (D-023 item 12). `--audio-offset`/`--drop-early-notes`: D-006a.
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
  ~6 min. One player, one guitar, amp + microphone. Each piece gets an onset-alignment check (pre-registered estimator: onset-strength envelope at hop 256 on 22.05 kHz audio, cross-correlation against a 10 ms-binned label impulse train, lag range ±200 ms); a piece with |offset| > 50 ms is excluded and listed in `results/benchmark.json`.
  Labels: union of the six per-string `note_midi` annotations. md5 of all 12 wavs and jams checked against the Zenodo API.
  Pre-registered use: the EGSet12 evaluation is run only through `scripts/benchmark.py --final`, which writes the run
  count to `results/final_runs.json`; no parameter choice may read EGSet12 metrics (T-040 checks the tuning log);
  every run is disclosed at G-001. An **append-only log** `results/final_runs.log` (columns `n, utc, benchmark_commit, params_sha256, datasets_sha256, instrument, f1_micro`; rows of one invocation share `n`) is committed with each result; CI checks that the distinct `n` equals the run count of `final_runs.json` (D-027 item 14). `--final` also reports the **default-parameter** F1 as `heldout.f1_default_params` (D-027 item 14). If G-001 returns `iterate`, EGSet12 is *not* replaced: the next result is reported
  as "second look" (run count 2) and G-001 is told so. A new clean set is accepted only if the human supplies one. Reported both with and without exclusions and at 50 and 100 ms onset tolerance. The annotation method of EGSet12 is undocumented (C-034); the README says so.
  Suggested G-001 reading (the human decides): `proceed` if the point estimate ≥ 0.70 and the CI lower bound ≥ 0.50.
- Statistic: micro-averaged note F1 computed from **summed** `mir_eval.transcription.match_notes` counts (not an average of per-track F1),
  plus a 95 % bootstrap CI (resample pieces, 10 000 draws, seed 0). With 12 pieces the CI is wide; G-001 decides on the point estimate and
  the CI together (GATES.md), and A-004 is a target only.
- Bass: **Slakh2100-redux** (Zenodo 4599666, CC BY 4.0) **test split**; every source with `inst_class == "Bass"` and `audio_rendered: true`;
  reference notes from that source's MIDI; a track without such a source is *excluded and listed* (not a silent skip); T-042 compares
  processed + excluded to the 151 test tracks. Hardware and wall-clock are recorded; the extraction needs ≥ 120 GB free disk or a streaming extractor with retry — otherwise bass is "not measured". Download is one 104.3 GB tarball (stream-extract `test/*/metadata.yaml`, bass stems and MIDI;
  requires ~15 GB free disk after extraction). If the host cannot fetch it, bass evidence = BabySlakh is **not** accepted as a substitute;
  S-010 reports bass as "not measured" and G-001 decides (R4–R6 apply per instrument). Slakh test tracks are not in basic-pitch's training tracks (C-033),
  though synthesis patches overlap. Evaluation only; bass uses the D-005 bass defaults. Results are labelled "synthetic bass" (R-006); there is no
  real-instrument bass evidence, and SC-4 for bass rests on this plus G-002 play-testing (stated in the README).
- Scored stage: the output of `clean.run` (post-clean, pre-fretmap), with standard tuning E, `--max-fret 24`, capo 0 for both instruments; reference notes are not filtered, so out-of-range notes count as misses.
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
- dropped-note fraction from D-007/D-008: warn above 0.05 (same integer rule as D-007 / D-024 item 1), printed in the summary line.
Warn → message + continue. Hard-fail → `QualityError` (exit 7) unless `--force`. With `--review` the tool stops after writing `notes.mid`
(tempo map = the D-006 grid), `arrangement.xml`, `pianoroll.png`, `notes.json`, `report.json` (D-026 item 4). Resume (S-019): `--resume-from transcribe` re-runs every stage after
transcription using the cached `model_output`/`events_raw.json` (a forced `--resume-from` with a mismatching audio hash → `InputError`; a params-hash mismatch restarts from `transcribe`, D-023 item 13);
`--resume-from xml` reads `work/<slug>/arrangement.xml` (user-edited; parsed with defusedxml, validated by D-018), never overwrites it, writes `arrangement.regen.xml` and `notes.mid` (D-026 item 3, D-027 item 4) and continues from SNG conversion.

## D-014 Provenance and determinism
Every `notes.json`, `report.json` and benchmark result embeds: git commit, `requirements-<os>.lock` SHA-256, seed, all CLI parameters,
UTC timestamp, hostname-free hardware string (`platform.machine()`, CPU count), `OMP_NUM_THREADS`, basic-pitch version and backend (TensorFlow or CoreML),
and the vendored pyrocksmith commit (git commit and lock hash come from `a2rs/_build_info.json`, written at build time; the value `"unknown"` is accepted when running from a plain wheel; the vendored commit is read from `a2rs/_vendor/VENDORED.md`, created in S-020; before that the field is `"unvendored"`).
Determinism scope: `notes.json` and `arrangement.xml` are byte-identical across runs on the same OS (T-071, excluding timestamps and `lastConversionDateTime`).
**Package bytes are intentionally not deterministic** (D-010a IDs); T-051/T-071 compare package *content* with ID fields masked.

## D-015 Wwise in CI and fixtures
CI (Linux, no Wwise) uses `--audio-wem PATH --audio-length SEC`. The CI WEM fixture is `BWV0573_wwise.wem` (Rocksmith2014.NET MIT test suite, sha256 91746e9c…).
T-025 (frozen, packaging proof) uses `BWV0573_wave.wav` as the stem with `--bpm 120 --first-beat 0`, a committed synthetic `events_raw.json` whose first note is at 4 s (via `--events-json`) and the 42.48 s WEM, so lead-in and length checks pass deterministically. The **real-audio** chart (full transcription of BWV0573 with `--drop-early-notes`, instrument chosen so the dropped fraction ≤ 10 %) is built in S-030 and is the first G-002 package, so the in-game sync check is meaningful. Real Wwise conversion is verified only on a human-provided host (S-023, G-002).
If Wwise conversion fails on every available host → `--audio-wem` becomes the documented workflow and SC-1 is downgraded — human decision.

## D-016 SNG conversion (port) and oracle
Port Rocksmith2014.NET `src/Rocksmith2014.Conversion/` (XmlToSng, XmlToSngNote, XmlToSngLevel, ConvertInstrumental, AccuData, NoteFlagFunctions,
Utils — 1 118 F# lines at b87c9a3) **plus the instrumental XML reader types it consumes** (the reader is C#: Rocksmith2014.XML, 4 538 lines including writers; S-021 action 0 counts the needed subset with `wc` and records it in C-027). Time strings are parsed as `TimeCodeFromFloatString` does — **truncated** to 3 decimals, not rounded
Vocals conversion is out of scope. The port is written into `a2rs/sng/`. Port function by function; F# function names go in the docstrings.
SNG sections for the port: the keys of the parsed vendored `Song` container in struct order (no hand-written list: `compare_sections` iterates the container keys, and per-level arrays — notes, anchors, fingerprints, … — are compared inside each level) (S-021 runs T-067 after each section by comparing that
section of the converted vs oracle container; the whole-song T-067 remains the done-when).
**Oracle (T-067)**: for each oracle XML (D-020) `from_xml(xml)` must equal `Song.parse` of the oracle SNG that Rocksmith2014.NET's `ConvertInstrumental.xmlToSng` produces **directly** from the same XML (no PackageBuilder in between),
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
E004 and E013 need their extra arguments (D-002). Rules E010–E012 describe *generated* charts; the upstream fixtures the four upstream fixtures (`instrumental.xml`, `instrumental_capo.xml`, `arr_lead_RS2.xml`, `arr_bass_RS2.xml`) (human-made) are checked for E001–E009 only and must produce zero errors there (T-026). W004 EbeatAfterSongLength (warning; the lead fixture has one).

## D-019 Wwise driver
Port of Rocksmith2014.NET `Rocksmith2014.Audio/Wwise/Wwise.fs` + `WwiseFinder.fs` (216 lines): locate WwiseConsole (supported years = those verified in S-023;
initially 2019/2021/2022/2023 from the ported finder; Windows `WWISEROOT`/Program Files, macOS /Applications/Audiokinetic, Linux via Wine prefix; `WWISEROOT` is
also the test hook for a fake console). With several versions installed: the newest supported. Extract the matching MIT template project (`wwise20XX.zip` vendored into
`a2rs/_vendor/wwise_templates/`); copy input WAV to `Originals/SFX/Audio.wav`; run `WwiseConsole generate-soundbank Template.wproj --platform Windows --language
"English(US)" --no-decode --quiet` with an argument list (never a shell string), **600 s timeout** (`--wwise-timeout`) → `WwiseFailed` (exit 12); copy the WEM from
`.cache/Windows/SFX`; **fix the header** as `Wwise.fs` `fixHeader` does (write `3u` at byte offset 40; T-076 checks `RIFF/WAVE`, 48 kHz, 2 channels, `u32@40 == 3`).
Input WAV: 48 kHz 16-bit stereo (resampled with soundfile/resampy). Audio is **not** normalised; as in `Volume.fs` the song/preview volume written to the BNK/manifest is
`round_half_away_from_zero(−16 − L, 1)` (upstream `MidpointRounding.AwayFromZero`) where L is the BS.1770 integrated loudness (0.0 if L is −∞), computed with pyloudnorm and cross-checked against the upstream known value
(T-069: `BWV0573_wave.wav`, `-0.2`, also for the ogg/flac variants; if pyloudnorm differs by more than 0.05, port `LufsMeter.fs`).
Newer Wwise (2024+): not supported until a template is created and verified per R10 (a template made for a newer major has no oracle and contains Audiokinetic
factory `.wwu` files → THIRD_PARTY.md). T-050's message names the verified versions and the installation steps.

## D-020 Oracle generation (development-only .NET; step S-005; rewritten in v3.2)
Purpose: exact reference outputs from the real F# code on *our* inputs (R-101, R-134). Two oracle kinds, because `PackageBuilder` rewrites its input :
1. **SNG oracles** (all oracle XMLs, including the upstream fixtures): produced by calling `ConvertInstrumental.xmlToSng (InstrumentalArrangement.Load xml)` directly and serialising the SNG as plaintext. Nothing in between mutates the XML.
2. **Package oracles** (only the hand-built cases, which are fixed points of the builder): built with `PackageBuilder` using `GenerateDD=false`, `ApplyImprovements=false`, `ForcePhraseCreation=false`,
   `BuilderVersion="a2rs-oracle"` (also the literal in every oracle `project.json`, D-024 item 11), `Author="a2rs"`. A case is accepted only if it is a **fixed point of `setupInstrumental`**: arrangement version 8, ≥ 4 phrase iterations, frets ≤ 22 or `ignore`,
   an anchor at each iteration start, equal chord-note sustains, clean phrase names; proved by `SaveDebugFiles=true` — the parsed debug XML must semantically equal the normalised input (D-023 item 9), else the case is rejected.
Cases (named): SNG-only: `fix_instrumental`, `fix_instrumental_capo`, `fix_lead`, `fix_bass` (upstream XML fixtures); SNG + package: `flat_guitar` (chords, handShapes, bends, slides, hopo, an anchor of width 5; 4+-decimal times are in the SNG-only case `fix_ms`, D-023 item 9),
`flat_bass` (4-string), `flat_capo2` (guitar, capo 2). Project JSON = the `integration_project.json` field set (Version, DLCKey, ArtistName, Title, AlbumName, Year, AlbumArtFile, AudioFile, AudioPreviewFile,
AudioPreviewStartTime, Arrangements, Tones) with `AudioFile=BWV0573.wem`/`BWV0573_wwise.wem`, `AudioPreviewFile=BWV0573_preview.wem`, `AlbumArtFile=cover.png` (all MIT fixtures copied in S-005).
**Volatile fields are pre-declared** (with F# line references) before running: `LastConversionDateTime` (`XmlToSng.fs:256`, `AttributesCreation.fs:411`), all random bank/sound/bus/action/persistent/master IDs
(`RandomGenerator`, `SoundBank.fs:289-291`), the WEM `fileID = abs(hash name)` (`SoundBank.fs:290`), showlight fog notes (`ShowLightGenerator.fs:49-76`), aggregate-graph `UUID`/`LLID` (`GraphItem.fs:23-24,38`), line endings (compared after parsing XML/JSON). The second run is a **fresh process ≥ 61 s later**; any difference outside
the pre-declared set means BLOCKED (not "add it to the list"). Each case runs from a fresh temporary copy (so a cached `auto_showlights.xml` cannot leak); the generator never writes under `tests/`.
Tooling: `tools/gen_oracles/` (`.fsproj` + README + committed `packages.lock.json`; restore with `--locked-mode`; D-023 item 10), built against Rocksmith2014.NET @ b87c9a3 with an **exact .NET 10.0.x SDK recorded in `GENERATOR.md`** (the
upstream repo has no `global.json`; the projects target `net10.0`). DDS creation needs `Magick.NET-Q8-x64`, so the machine must be **x64** (Windows/Linux/macOS-Intel). Run it in a disposable VM or container; the harness is committed and reviewed *before* it is run.
Outputs under `tests/oracle/` with `LICENSE-Rocksmith2014.NET` and `ORACLE_MANIFEST.sha256`: `sng/<case>.sng`, `package/<case>/` (unpacked entries), per-case `ids.json` (D-023 item 6; parsed from the output by `tools/gen_oracles/extract_ids.py`),
`volatile_fields.json` (the pre-declared list plus the observed diff), `GENERATOR.md` (SDK version, `dotnet --info`, OS, commit, harness hash, command log).
**Showlights**: the fog notes are random, so T-074 compares the beat-derived light structure only.
**Who runs it**: the agent sandbox cannot reach the .NET SDK or NuGet hosts (HTTP 403, tested 2026-12-03), so S-005 is **human-run or needs those hosts allowlisted** (PLAN S-005). Until it is done `state.json oracle.mode` = `pending`.
**Fallback "structural" mode (written now so choosing it needs no new review)** — `oracle.mode = "structural"`: T-066 parses the historic IntegrationTests reference BNK (made by DLC Builder v0.2.2), injects its IDs and requires a byte-identical rebuild;
T-067 compares `from_xml` against the SNGs inside the historic packages built from the same arrangement XMLs (`PSARC.Tests/test_p.psarc` lead/rhythm, RSTK-built) on structural fields only (counts of beats, phrases, sections, levels, notes, chords, anchors,
and every value that the F# source copies unchanged), listing each excluded field with the F# line that justifies it; T-073 compares against the historic xblock after canonicalisation; T-074 compares key sets and project-derived values against the historic manifest/HSAN (as in v3).
Structural mode is weaker: A-003's "exact oracle" claim is then withdrawn and the README says so.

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
| R3 | T-060..T-069 pass but G-002 in-game load fails | The **human** builds the same arrangement in DLC Builder (GUI; settings: DD off, improvements off, phrase creation off, an XML with ≥ 4 phrase iterations) and sends the package; the agent unpacks both with the vendored reader, diffs entry by entry, fixes the differing generator, re-runs G-002 (max 3 fix rounds, then BLOCKED) |
| R4 | Held-out (EGSet12 / Slakh bass) F1 < 0.50 | G-001 decision: stop, or evaluate an alternative model (research spike) |
| R5 | 0.50 ≤ F1 < 0.70 | G-001 decision: ship with documented accuracy, or iterate |
| R6 | F1 ≥ 0.70 | Record at G-001; proceed |
| R7 | Dependency advisory (pip-audit) in a runtime or dev lock | Upgrade within the lock if compatible; else record a waiver in SECURITY.md; escalate only high/critical (D-028 item 21) |
| R8 | Any frozen test believed wrong | Do not edit; write BLOCKED.md with evidence (Test Challenge Rule, PROTOCOL.md) |
| R9 | T-067 (SNG oracle) fails | Bisect by SNG section; fix the port against the F# source; never edit an oracle file; if the oracle itself looks wrong regenerate it (D-020) and log in DEVIATIONS.md |
| R10 | Required Wwise year is unobtainable | Create a template for the available major, run T-076 on it on a human host, record in S-023 and THIRD_PARTY.md; otherwise BLOCKED(human) |
| R11 | G-001 is needed again after `params.json` changes | Re-run S-010 and ask the human again (G-001 is invalidated by any change) |
| Default | Anything else | Most reversible option not expanding scope; log in DEVIATIONS.md; halt instead if it touches frozen tests, security, data integrity, a public interface or integrity |

## D-023 v3.3 clarifications (response to independent run 3; where this section and earlier text differ, **this section wins**)
**Test infrastructure**
1. **Helpers are frozen.** `a2rs/_testing.py` is removed. Comparison and parse helpers live in `tests/helpers/` (written in S-003, hashed into `FROZEN_MANIFEST`): `bnk.parse(bytes)->dict`, `sng.compare_sections(a: bytes, b: bytes, sections: list[str]) -> list[str]` (mismatch descriptions; sections = the keys of the vendored `Song`/`Level` containers in struct order, R-321),
   `arrangement.read_fretnotes(xml) -> list[tuple(onset, offset, string, fret, midi)]` (the XML-representable fields only: velocity and bend_cents are not compared), `psarc.read_entry`, `masks.py` (item 3), `project_loader.py` (item 6) and `benchmark_checks.py` (`check_tuning_log(params_path)->list[str]`, `cache_key(path, lock_hash)->str`, `micro_f1(counts: list[tuple[int,int,int]])->float`; `scripts/benchmark.py` imports these, and so cannot grade itself).
2. **Stubs in S-003** cover D-002 plus `provenance.collect(cli_args: dict) -> dict`, `params.load(instrument) -> TranscribeParams`, `scripts/benchmark.py` and `scripts/wwise_selftest.py` (importable through `tests/conftest.py` adding `scripts/` to `sys.path`). The red run means "fails with NotImplementedError or a missing artefact; **0 collection errors**". The fake-console variant of T-076 is a normal (red) test; only the real-host variant carries `@pytest.mark.wwise_host`. T-054 and T-068 are CI jobs (`audit.yml`, `crosscheck.yml`, created in S-024, not frozen by hash but pinned by `requirements-*.lock`/`tools/crosscheck/package-lock.json`).
3. **One shared mask list** (`tests/helpers/masks.py`) is used by T-051, T-071, T-074, T-078: persistent/master/bank/sound/bus/action IDs, WEM `fileID` hash, aggregate-graph `UUID`/`LLID` (replaced by a placeholder keyed by (canonical, name)), showlight fog notes, `LastConversionDateTime`/`lastConversionDateTime`, line endings.
4. **Generated fixtures.** Only small non-audio files are committed under `tests/fixtures/generated/` (`events_raw.json`, expected JSON, stub-WEM parameters); all audio is rendered by `make_fixtures.py` at test time into a tmp dir (seed 0). `tests/fixtures/make_stub_wem.py duration_s` writes a header-valid stub WEM (RIFF/`fmt ` with sample count for the duration, ≥ 72 000 bytes of dummy data) so lengths can match any fixture.
5. **Fixture path table** (final repo paths, written by S-005): upstream files keep their repo-root path under `tests/fixtures/rsnet/` using the *full* path, e.g. `tests/fixtures/rsnet/tests/Rocksmith2014.Conversion.Tests/instrumental.xml` (the four upstream `instrumental.xml` files have two distinct contents: Conversion.Tests = XML.Tests md5 9c14e040…, DLCProject.Tests = DLCBuilder.Domain.Tests md5 7849a6ab…; `fix_instrumental` = Conversion.Tests). Wwise zips: `tests/fixtures/rsnet/src/Rocksmith2014.Audio/Wwise/wwise*.zip`. `integration_project.json` stays at `tests/fixtures/rsnet/integration_project.json` (S-001). Every step and test uses these paths.
**Oracles (D-020 amendments)**
6. **Per-case oracle inputs and IDs.** `tests/oracle/package/<case>/{project.json, tones/*.json, ids.json, <unpacked entries>}`; `ids.json` shape `{"main":{…},"preview":{…},"persistent_id":str,"master_id":int}` per case (there is no top-level `tests/oracle/ids.json`). `project.json` holds exactly the a2rs default values for every field in item 7 (so a2rs's own defaults are what is tested). `tests/helpers/project_loader.py` builds a `Project` from it (frozen).
7. **Interface fields added (R-304).** `ArrangementInput`: `persistent_id: str`, `master_id: int`, `scroll_speed: float = 1.3`, `priority: int = 0`, `route_mask: int`, `bass_picked: bool = False`, `tuning_pitch: float = 440.0` (all with the upstream defaults named in `AttributesCreation.fs`). `Meta`: `version: str`, sort values (`artist_sort`, `title_sort`, `album_sort`), `builder_version: str = "a2rs <version>"`, `author: str = "a2rs"`, `app_id: int = 248750`. Tone file = the full tone object (`Name`, `Key`, `Volume`, `ToneDescriptors`, `NameSeparator`, `GearList`); a2rs writes `Key = <dlc_key lower>_<guitar|bass>`. D-020 package cases use `builder_version`/`author` identical to a2rs's so `toolkit.version` is comparable.
8. **Volatile set additions:** aggregate-graph `UUID` and `LLID` (`GraphItem.fs:23-24,38`). Added **before** the run, to the pre-declared set.
9. **`flat_guitar` and the fixed-point test (R-302).** 4+-decimal time values move to an SNG-only case `fix_ms`. For package cases the harness first passes each XML through `Load → Save`, commits that normalised XML as the oracle input, and the fixed-point test is *semantic* equality of the parsed debug XML and the normalised input after a truncating parse (not textual).
10. **Harness** is an `.fsproj` with `RestorePackagesWithLockFile=true` and ProjectReferences to the pinned upstream projects; its `packages.lock.json` is committed and restored with `--locked-mode`.
11. **float32 rule (T-074).** Manifest fields typed float32 in `Attributes.fs` (DynamicVisualDensity, NotesHard, Score_PNV, SongAverageTempo, SongLength, …; list kept in `tests/helpers/masks.py`) are compared after `struct.pack('<f')` round-trip; integers exactly.
**Pipeline**
12. **`--events-json PATH`** (test/advanced input): skips transcription and takes events validated against the `events_raw.json` schema (SCHEMAS.md). T-025 and T-070 use it; the `--resume-from` cache rule (D-013) is unchanged and not used by frozen tests.
13. **Resume.** A plain rerun with the same `--work` auto-resumes when the `state.json` audio and params hashes match, else it starts over with a warning; `--resume-from {transcribe,xml}` forces the stage and requires matching audio hash. Stage names in order: `load`, `transcribe`, `clean`, `beats`, `lead_in`, `fretmap`, `arrangement`, `validate`, `wem`, `package`, `verify`; fault hooks are `"<stage>:start"` / `"<stage>:done"`. `pipeline.run(args: RunArgs, fault_hook=None)` where `RunArgs` is a frozen dataclass mirroring D-011 (field names = flag names with `_`); `cli.main` builds it. A subprocess test uses `A2RS_FAULT=<stage>:<start|done>:kill` read by `cli.main`.
14. **Length rule (CR-313/R-306).** `songLength` = audio duration incl. lead-in; with `--audio-wem` it is the WEM header duration and `--audio-length` is only a cross-check. Therefore **every test pairing a stub or real WEM with a chart renders its fixture at the WEM duration** (stub WEMs via item 4). T-070 runs the 240 s fixture through real transcription up to `arrangement.xml` (`--review`) for the time/RSS measurement, then packages with a 240 s stub WEM (timed separately); NFR-1 is the sum.
15. **Strict and dropped fraction.** `clean.run(..., strict: bool = False)` raises `RangeError` when `dropped/n_events_after_min_duration > 0.05` with `strict` (T-032); the pipeline recomputes the combined fraction (clean + early-drop + fretmap drops) over the same denominator and applies D-007's thresholds. Exit 5 (`NoNotesError`) = zero notes **after** lead-in drops and fret mapping. `--tuning X --auto-tuning`: the explicit tuning is only the starting candidate; auto-tuning may replace it (reported).
16. **`arrangement.build(fretted: list[list[FretNote]], grid, tuning, capo, meta, song_length, max_fret=22, tone_key: str = "Tone_A")`**; it writes one `<tones>` entry `Tone_A` and `tonebase` = `Tone_A` (the manifest key from item 7 is a different string, set by `manifest.create`).
17. **Anchor span (CR-319):** span = max − min fret of fretted notes in `[t, t + 1 beat]`, the same set that fixes the anchor fret. **S-013 implements D-006 only; S-018 owns D-006a** (`apply_lead_in`, backwards grid extension).
18. **Range with capo (CR-321):** lowest/highest basic-pitch frequency = MIDI of (lowest open string + capo − 2 semitones) and (highest open string + capo + max_fret + 2 semitones), converted with A4 = 440 Hz. Only x/4-style time signatures with beat = quarter are supported; x/8 is rejected with `InputError` (D-006's dotted-quarter rule is removed).
19. **Fret mapping (CR-322):** export `MAX_SPAN = 4`; `FretResult.total_cost` = sum of state costs + transition costs (no drop penalty); `tests/helpers` re-implements the cost for T-013.
20. **Tone defaults (CR-312):** `default_tone_{guitar,bass}.json` = the full tone object from the fixture, indent 2, keys sorted, except `Key`; T-029 compares parsed JSON equality of the named sub-object.
21. **verify (CR-331/R-318):** `verify.run` returns a `VerifyReport`; the CLI maps `ok=False` to exit 14; `VerifyError` is raised only for unreadable input. A verify-side reader decompresses per block with `zlib.decompressobj().decompress(chunk, BLOCK_SIZE)`, a cumulative cap of 512 MB, and rejects any overshoot.
22. **Metadata (CR-329/CR-332):** `sanitise(s)` strips path separators and control characters and collapses `..`; invalid `--dlc-key` → `InputError` (2). PersistentID = `uuid4().hex.upper()` (32 hex digits).
23. **Provenance (CR-330):** `a2rs/_build_info.json` = `{"git_commit": str, "lock_sha256": str, "built_utc": ISO}` written by S-004's packaging config (absent → `"unknown"`); `a2rs/_vendor/VENDORED.md` (S-020) has lines `<path>: <upstream commit>`; `provenance.collect` reads both.
24. **Wwise seams (R-309):** `A2RS_WWISE_CONSOLE=<path>`, `A2RS_WWISE_VERSION=<year>`, `A2RS_WWISE_RUNNER={direct,wine}` override discovery; the fake console uses `direct`; T-050 sets `HOME` and `WWISEROOT` to temporary directories. Deviations from the upstream finder are listed here and in `a2rs/wwise.py`.
25. **Preview fades (R-316):** the port keeps upstream's 2.5 s fade-in and 3.0 s fade-out (Preview.fs); D-002/D-010 "0.5 s" is superseded.
**Benchmark and process**
26. **`results/benchmark.json`** additionally holds `datasets_sha256:{name:sha}`, `citations:[str]`, `string_fret_agreement:{guitarset, egset12}`, and `label:"held-out"` on `heldout` (SCHEMAS.md). G-001 R4–R6 use D-012's reading (point estimate ≥ 0.70 and CI lower bound ≥ 0.50 for `proceed`); "evaluate an alternative model" maps to `iterate`. A `--final` invocation = one run (`--instrument both` appends two log rows, one run). `.github/workflows/results.yml` (S-010) checks that `results/final_runs.log` rows equal the invocation count. If a dataset host is unreachable S-010 writes BLOCKED(human) naming the hosts to allowlist.
27. **T-054** = zero un-waived `pip-audit` advisories of any severity; each waiver in `SECURITY.md` carries the OSV/GHSA severity looked up by hand. **CI `tests` job** (S-004): `pytest -q -m "not datasets and not wwise_host"` on all three OS runners with Wwise faked; the T-053b mode assertion is POSIX-only.
28. **S-024 vs S-025 (R-312):** S-024 builds its cross-check package with `package.build` directly from the `flat_guitar` oracle XML and a stub WEM; T-068/T-077 on *pipeline* output are evidence of S-030.
29. **S-030 failure path (R-313/CR-333):** try bass then guitar with flags in order: none → `--bpm 120 --first-beat 0` (T-025's) → `--force` (exit 7) → `--auto-tuning`; record flags in `results/e2e.json`. If all fail, hand G-002 the T-025 synthetic-events package labelled "sync check limited"; otherwise BLOCKED with options.
30. **Validator:** E001–E013 and W001–W004 are all implemented; T-026 asserts the four upstream fixtures give 0 E-codes and that W004 fires on the lead fixture.
31. **S-010 and T-023 (R-217):** T-023 is a hard constraint in the tuning grid (configs that drop it below threshold are excluded) and S-010 runs `pytest -q` before writing `params.json`.
32. **Unfrozen risk rows:** a register status `mitigated … awaiting independent confirmation` counts as **open** for S-002's done-when (PROTOCOL.md).

## D-024 v3.4 clarifications (response to independent run 4; wins over D-023 and earlier text; the stale sentences it replaces were also edited in place)
1. **Strict threshold (R-403/CR-401).** Integer rule, denominator = events after the minimum-duration filter (`n`): warning when `dropped*100 > 5*n`; `RangeError` (exit 4) when `dropped*100 > 10*n` always, or `dropped*100 > 1*n` with `--strict`. D-023 item 15's "0.05" is superseded. T-032 uses n = 200: 1 dropped (0.5 %) → ok with strict; 6 dropped (3 %) → no warning-level issue without strict, `RangeError` with strict; 12 dropped (6 %) → warning only without strict; 25 dropped (12.5 %) → `RangeError`.
2. **`--events-json` vs `--resume-from` (R-401/CR-402).** They are mutually exclusive (`InputError`). T-025 and T-070's packaging phase use `--events-json` only. T-024 uses `--resume-from xml` (T-051 is a plain auto-resume, D-025 item 2; superseded in part by D-026 item 3). D-023 item 12's "and T-070" is struck: T-070 runs real transcription (item 14 of D-023).
3. **`apply_lead_in` (CR-403).** `apply_lead_in(grid, events, audio_mode: Literal["wwise","wem"], audio_offset: float = 0.0, drop_early: bool = False) -> LeadIn`; `LeadIn` gains `events: list[NoteEvent]` (shifted, early notes removed). `audio_offset` is the extra silence the supplied WEM has relative to the stem: with mode `"wem"` every event and beat time is shifted by `audio_offset` before the condition is evaluated (pad `P` stays 0); with `"wwise"` `audio_offset` must be 0 and the shift is `P`. `--first-beat` is already inside `grid`, so it is not a separate argument.
2b. **Module map (CR-404).** `a2rs.types`: `NoteEvent, FretNote, BeatGrid, Tuning, TUNINGS, Issue, Check, VerifyReport, BankIds, BnkIds, CleanResult, FretResult, ArrangementInput, Project, LeadIn, Meta, TranscribeParams`; `a2rs.errors`: `A2RSError` and subclasses; `a2rs.pipeline`: `RunArgs`, `run`, `apply_lead_in`; `a2rs.params`: `load`. S-003 creates `types.py` (fully implemented: dataclasses and `NoteEvent.__post_init__`, which raises `ValueError` for `offset <= onset`, `onset < 0`, `midi` outside 0..127 or `velocity` outside 0..1), `errors.py` (fully implemented) and stubs for everything else. **T-003 is therefore green at the red run** (the only exempt test, together with tests that need nothing but `types`/`errors`); S-003's done-when is "every other test fails; 0 collection errors".
4. **`ArrangementInput` field order (CR-405/CR-417).** `xml, tone, persistent_id, master_id, route_mask` (all required) then `scroll_speed=1.3, priority=0, bass_picked=False, tuning_pitch=440.0`. `route_mask` = 1 (guitar/Lead) or 4 (bass) as in `integration_project.json`. `persistent_id`/`master_id` are caller-supplied (the pipeline draws or reuses them via `ids.json`, D-010a). `package.build(project, out_dir, ids: BnkIds | None = None)` — its `persistent_id`/`master_id` arguments are removed. `project.json` holds explicit values for every field.
5. **`lock_sha256` (CR-406).** `a2rs/_build_info.json` = `{"git_commit", "lock_sha256", "built_utc"}`; when the file is absent `git_commit`/`lock_sha256` are `"unknown"`. The transcription cache key uses `lock_sha256` (the string `"unknown"` is allowed).
6. **S-010 order (R-402/CR-407).** S-010 depends on S-018 and runs after it (glance list updated). Its rule: T-023 is a hard constraint on the grid, and before writing `params.json` it runs `pytest -q -m "not datasets and not wwise_host"` restricted to the tests of steps whose checkpoint is `done` — all must be green.
7. **`oracle.mode` = `pending|exact|structural`** everywhere (R-407). S-005 writes `exact` or `structural`.
8. **Frozen T-068 (R-413).** `tools/crosscheck/check.js` is written in S-003 and hashed into `FROZEN_MANIFEST`; S-024 adds only workflows and `package-lock.json`.
9. **T-069 (R-411).** `a2rs.package.volume.compute(wav: Path) -> float` (pyloudnorm integrated loudness; `round half away from zero` to 1 decimal of `-16 - L`); T-069 calls it.
10. **T-023 (R-412/CR-420).** Run `a2rs build` with `--review` on the rendered synthetic fixture (seed 0, fixed note set in `make_fixtures.py`); score `notes.json` `fretted` (onset, midi) with `mir_eval.transcription.match_notes`, 50 ms, 50 cents, `offset_ratio=None`; thresholds 0.90 guitar / 0.85 bass were measured with TensorFlow on Linux, so T-023 carries `@pytest.mark.linux_tf` and is skipped (reported) on other runners.
11. **builder_version (R-405).** The oracle `project.json` files use `builder_version = "a2rs-oracle"`, `author = "a2rs"`; T-074 builds its `Project` from `project.json`, never from the installed package version; D-020 and D-023 item 7 are read accordingly (the wheel version is only the runtime default).
12. **Oracle cases (R-406/CR-414).** Eight SNG cases: `fix_instrumental` (= upstream Conversion.Tests `instrumental.xml`), `fix_instrumental_capo` (`instrumental_capo.xml`), `fix_lead` (`arr_lead_RS2.xml`), `fix_bass` (`arr_bass_RS2.xml`), `fix_ms`, `flat_guitar`, `flat_bass`, `flat_capo2`. T-067 iterates `tests/oracle/ORACLE_MANIFEST.sha256` and asserts `fix_ms` is present. T-026 uses the four upstream fixtures and requires **zero errors among E001–E009** (E010–E012 are for generated charts, as D-018 says); D-023 item 30 is read that way.
13. **T-029 (R-408/CR-433):** parsed-JSON equality of `GearList`, `ToneDescriptors`, `NameSeparator`, `Volume`, `IsCustom` with the fixture tone, and `Key == "<dlc_key lower>_<guitar|bass>"`.
14. **Stale rows fixed (R-409, R-410, R-414, R-415, R-416):** S-013 implements D-006 only (D-006 step 6's x/8 clause removed); S-024 builds the cross-check package from `flat_guitar` and lists `audit.yml` and `package-lock.json`; SPEC conventions no longer say generated audio is committed; T-054 reads "zero un-waived advisories" (R7 likewise); S-017 lists W001–W004; ENVIRONMENT uses `npm ci --ignore-scripts`; upstream `LICENSE` is copied as `LICENSE-Rocksmith2014.NET` (not located with `git ls-files | grep`).
15. **Fixture path table (CR-423).** S-005 commits `tests/fixtures/rsnet/PATHS.md` (one row per fixture: logical name → full path under `tests/fixtures/rsnet/`); every other file refers to fixtures by logical name through it, and `tests/helpers/paths.py` (frozen, S-003) resolves names from `PATHS.md`.
16. **T-050 hermetic (R-417):** adds `A2RS_WWISE_SEARCH=none` (disables default install locations); T-050 sets it. **T-071 (R-418):** two runs with separate fresh work dirs. **Fault hook (R-419):** `A2RS_FAULT` is honoured only when `A2RS_TESTING=1` is also set, and a warning is logged when active.
17. **Strum rule (CR-410).** The strum extension applies only to clusters of **at least three** onsets; two-onset clusters use only the 30 ms window.
18. **Hashes and resume (CR-411).** `params_sha256` = SHA-256 of canonical JSON of (`params.json` values for the instrument + all CLI parameters that affect output: instrument, tuning, capo, max_fret, bpm, first_beat, time_signature, auto_tuning, audio_offset, drop_early_notes, strict, force). A mismatch re-runs from `transcribe` (all stages) with a warning; a forced `--resume-from` with a mismatching audio hash → `InputError`.
19. **Output name (CR-412).** The package is `<out>/<dlc_key lower>_p.psarc`; `pipeline.run` returns that path.
20. **`tests/expected/psarc_entries_{guitar,bass}.json` (CR-413).** `{"schema_version":1,"entries":[str]}` with tokens `<key>`, `<arr>`, `<fileid>`, `<mainbank>`, `<previewbank>` in place of generated names.
21. **E013 and CLI validation (CR-418).** The CLI validates `--dlc-key` first (`InputError`, exit 2); E013 (exit 10) is checked by `validate.check` on `--resume-from xml` input and as a safety net.
22. **Phrase iterations (CR-424).** COUNT and END do not count as iterations. Iteration length = `min(8 bars, ceil(total_bars / 4))` further capped for long songs by `ceil(total_bars / 90)` as in D-009, so any song of ≥ 4 bars yields ≥ 4 iterations; < 4 bars → `InputError`.
23. **Grid vs `songLength` (CR-425).** Beats and ebeats beyond `songLength` are dropped and the grid is extended up to `songLength` when shorter; `BWV0573_wave.wav` duration is recorded in the S13 spike and must equal the WEM duration ±0.01 s.
24. **S-030 loop (CR-426).** Outer loop instrument (bass, guitar); inner loop cumulative flag sets: `{--drop-early-notes}` → `+ --bpm 120 --first-beat 0` → `+ --force` → `+ --auto-tuning`; first run with exit 0 and dropped fraction ≤ 10 % wins; the wav and WEM start together (verified in the S13 spike; otherwise `--audio-offset`).
25. **Post-XML `report.json` fields (CR-427).** Added: `package:{psarc: str, sha256: str, wem_source: "wwise"|"wem", wem_seconds: float}`; `grid.beats` is a count. T-072b checks the key/type list in `tests/helpers/schemas.py` (frozen).
26. **VENDORED.md (CR-428):** `a2rs/_vendor/VENDORED.md`; `vendored_rocksmith_commit` = the commit on the `rocksmith/` line.
27. **Validator default (CR-429):** `validate.check(..., max_fret: int = 22, ...)`; x/8 rejection is raised by `beats.grid(ts=...)` (and therefore by the CLI).
28. **`--first-beat` (CR-430):** the first downbeat is the grid beat nearest to `--first-beat`.
29. **Work layout (CR-431/432):** adds `ids.json`; slug = lowercase title with each run of characters outside `[a-z0-9_]` replaced by one `_`, trimmed of `_`, truncated to 40, `untitled` if empty (the stem filename is used first when no title is given). `notes.mid` = post-lead-in `FretNote` events with the tempo map of the shifted grid, GM program 25 (guitar) / 33 (bass).
30. **Benchmark logs (CR-421/422).** One row of `final_runs.log`/`final_runs.json` = one instrument evaluation; rows of one invocation share `n`; the `results.yml` check requires the number of distinct `n` to equal `runs` in `final_runs.json`; rows add `datasets_sha256`. `upper_bound` gains `excluded:[{id, reason}]` and `n_excerpts` = processed excerpts.
31. **Provenance (CR-439):** `provenance.collect(cli_args: dict) -> dict`; `hardware` = `platform.machine()`.
32. **Precedence (CR-438):** D-024 > D-023 > earlier text. This is repeated in HANDOFF.md and PROTOCOL.md.

## D-025 v3.5 clarifications (response to independent run 5, the last permitted run; wins over D-024, D-023 and earlier text)
1. **Determinism comparisons (R-501).** T-051 and T-071 compare JSON artefacts with the `provenance` object removed, XML with `lastConversionDateTime` removed; `tests/helpers/masks.py` gains `strip_provenance(obj)`. "Byte-identical" is read after that normalisation.
2. **Pre-S-025 behaviour and `--resume-from xml` (R-502, CR-510/511).** Until S-025 exists a run without `--review` stops after `validate`, exits 0 and warns "post-XML stages not built". `--resume-from xml` parses `arrangement.xml` with `parse_arrangement`, writes `arrangement.regen.xml` and `notes.mid` into the run's work dir and never overwrites the XML (D-026 item 3; T-024 compares the original against the regenerated file) and, from S-025 on, continues with the post-XML stages; the audio pad `P` is `report.json lead_in.pad_s` of the first run (missing → `InputError`), and the edited XML's `songLength` must equal audio + `P` within 0.5 s. T-024 and T-051 pass `--review`; T-051's rerun is a plain auto-resume (D-023 item 13), **not** `--resume-from xml` (D-024 item 2 is corrected).
3. **Bass octave suppression and T-023 thresholds (R-503, CR-502).** `clean.run` always applies the suppression rule (T-030 frozen). S-012 records bass F1 with and without it on the S3 spike audio; if suppression lowers F1 by more than 0.02, S-012 writes BLOCKED.md (there is no DEVIATIONS route). **Before the freeze S-003 runs spike S14** on the exact `make_fixtures.py` note sets (guitar and bass, seed 0) and writes `tests/fixtures/generated/t023_thresholds.json` from the S14 upper bound U minus 0.10 (D-026 item 1; the earlier −0.03 rule and the 0.70 condition are superseded: BLOCKED if U < 0.80). T-023 reads that file (frozen with the other fixtures).
4. **notes.json time base (R-504, CR-509).** `notes.json` `events` and `fretted` are in **original-audio seconds** (the pipeline subtracts `lead_in.pad_s + lead_in.offset_s` when writing); `arrangement.xml` and `notes.mid` are chart time (after lead-in). T-023 scores `notes.json` directly.
5. **Params seam (R-505, CR-505).** `params.load` honours `A2RS_PARAMS_PATH` (path to an alternative `params.json`); S-010 evaluates every grid candidate with `A2RS_PARAMS_PATH` pointing at a temporary file (running T-023's pipeline path on the S14 fixture), then writes `a2rs/params.json` once. When the variable is set, a warning is logged and the path goes into `provenance.cli`.
6. **Phrase iterations (R-506, CR-504).** `iter = max(ceil(N / 90), min(8, floor(N / 4)))` bars with N = bars from the first default-phrase downbeat to END; ≥ 4 iterations for N ≥ 4 and ≤ 90 iterations. D-024 item 22 is superseded; fewer than 4 bars → `InputError`.
7. **Warning thresholds (R-507, CR-503).** One rule for `clean.run`, the pipeline proxy and D-013: warn above 5 %, `RangeError` above 10 % (above 1 % with `--strict`), all integer comparisons on the combined fraction.
8. **T-026 inputs (R-508).** S-005 commits `research/spikes/S13-fixtures/fixture_facts.py` and its output: for each upstream fixture max fret, `<capo>`, `ignore` count, fretted notes outside their anchor, time monotonicity. T-026 passes per-fixture `max_fret`/`capo` from that record; `ignore="1"` notes are exempt from E004; `validate.check` takes the capo from its argument.
9. **S-003 stubs (R-509).** The vendored stub also provides `crypto.py`, `psarc.py`, `sng.py` exporting `PSARC, Song, decrypt_sng, encrypt_sng, WIN_KEY, MAC_KEY` (raising NotImplementedError when used); `tests/helpers` import vendored modules lazily.
10. **T-069 (R-512).** S-005's S13 spike records the pyloudnorm L for the wav, ogg and flac variants; T-069 asserts wav and flac exactly (−0.2) and ogg within ±0.1 unless the record shows −0.2.
11. **Hash scope (R-513, CR-522).** `params_sha256` additionally covers the SHA-256 of `--events-json`, `--audio-wem` and the values of `--audio-length`, artist, title, album, year, art (file hash), dlc_key, preview_start.
12. **CI (R-514, CR-518/519).** `scripts/benchmark.py` imports bench-only packages inside functions; the `tests` job installs the runtime, dev and bench locks, compiles the dev lock with `--universal`, and runs pytest behind a failing `dotnet` shim (NFR-6 evidence, D-027 item 2); `scripts/ci_local.sh` runs the CI steps in order; `scripts/write_build_info.py` writes `a2rs/_build_info.json` (called in CI and before `uv build`); the fake WwiseConsole is a Python file invoked through a `.cmd`/shell shim; markers (`datasets`, `wwise_host`, `linux_tf`) are registered in `pyproject.toml` (S-004).
13. **T-050 (CR-506).** T-050 calls `a2rs.wwise.convert` and asserts the exception class, `exit_code` and message (missing Wwise → `WwiseNotFound`/11, failing console → `WwiseFailed`/12); the CLI mapping is covered by T-078 in S-025. **T-075** is split: function-level (`load_or_draw`, S-022) and CLI-level (`--new-ids`, S-025).
14. **Defaults (CR-515).** `Meta.version = "1"`, `*_sort = ""` meaning the plain value; oracle `project.json` is written in a2rs field names (the harness converts to upstream PascalCase); `volume_preview = volume_main` when no preview WAV (`--audio-wem` mode).
15. **verify checks (CR-512/524).** `verify.run` performs checks with fixed ids: `toc`, `entries` (aggregate graph and manifest agree with the entry list), `sng_counts`, `lengths`, `note_times`, `banks`, `key`. T-061's comparison with `tests/expected/psarc_entries_*.json` lives in the test. `a2rs build` runs `verify` after packaging; failure → exit 14, the package is kept and flagged in `report.json`.
16. **`RunArgs` (CR-525).** Frozen dataclass: `stem: Path, instrument: str, tuning: str | tuple[int, ...] = "E", capo: int = 0, max_fret: int = 22, bpm: float | None = None, first_beat: float | None = None, time_signature: tuple[int, int] = (4, 4), auto_tuning: bool = False, strict: bool = False, force: bool = False, artist/title/album: str | None = None, year: int | None = None, art: Path | None = None, dlc_key: str | None = None, preview_start: float | None = None, audio_wem: Path | None = None, audio_length: float | None = None, audio_wem_preview: Path | None = None, audio_offset: float = 0.0, drop_early_notes: bool = False, wwise_timeout: int = 600, new_ids: bool = False, review: bool = False, resume_from: str | None = None, events_json: Path | None = None, out: Path = Path("out"), work: Path | None = None, seed: int = 0`. `clean` still runs on `--events-json` events.
17. **SCHEMAS (CR-516).** `e2e.json` rows gain `flags:[str]`; `results/perf.json` = `{case, seconds, peak_rss_mb, machine}`; `schema_version` is exempt for list-valued files (`e2e.json`, `env.json`) and `ids.json`; `final_runs.log` columns: `n, utc, benchmark_commit, params_sha256, datasets_sha256, instrument, f1_micro`.
18. **Outputs and order (CR-517).** S-003 Outputs also: `tools/crosscheck/check.js`, `scripts/benchmark.py`, `scripts/wwise_selftest.py`, `tests/conftest.py`, `tests/helpers/**`, `tests/fixtures/generated/t023_thresholds.json`; the FROZEN header is added **before** hashing. S-010 Outputs also `results/final_runs.log`, `.github/workflows/results.yml`. S-011 Outputs add `a2rs/meta.py` and `a2rs/io.py`; S-018 may write with plain `open` until `io.atomic_write` exists. `a2rs/package/ids.py` and `a2rs/package/volume.py` are written in S-022.
19. **Binaries (CR-521).** The "no binaries" rule excepts the manifest-listed fixtures and the vendored runtime assets listed in `a2rs/_vendor/VENDORED.md` and THIRD_PARTY.md.
20. **S-005 (CR-523).** PATHS.md names every `.sng` and `.xml` by full path (and md5 where names collide) and lists `integration_project.json`; Action 6 also records the wav duration.
21. **Run counting (MC-502).** Every mechanical check is run by a fresh-context agent that executes scripts; all such runs count towards the cap. DEV-008's contrary sentence is withdrawn.

## D-026 v3.6 clarifications (response to independent run 6; wins over D-025 and earlier text)
1. **T-023 fixture and thresholds (R-601, R-602, CR-601, CR-617).** Fixture contract (`make_fixtures.py`, seed 0): guitar and bass each 20 bars at 120 bpm (40 s; D-027 item 16), run with `--bpm 120 --first-beat 0`, first note at 4.0 s or later (so `lead_in.pad_s == 0`, asserted), ≥ 60 notes, E-minor-pentatonic pitches inside the instrument's range for tuning E, onsets on the 0.5 s grid, note length 0.4 s, velocity 0.6, last note ending before the audio end. The same generator rule (guitar, 73 quarter-note-grid notes from 4.0 s to 40.0 s) produces the committed `events_raw.json` of T-025 (last note ends before 42.48 s). **Spike S14 procedure:** run `basic_pitch.inference.predict` with the D-005 default parameters on the rendered fixture audio and score `(onset, midi)` with `match_notes` (50 ms, 50 cents, `offset_ratio=None`); that F1 `U` is an **upper bound** for the pipeline; thresholds = `min(0.90 | 0.85, floor(U − 0.10, 0.01))` (0.10 covers clean/fretmap loss, runner differences and one note = at most 0.017). `t023_thresholds.json` stores `{guitar, bass, U_guitar, U_bass}` and is hashed. If `U < 0.80` for either instrument S-003 writes BLOCKED.md. D-025 item 3's `−0.03` margin is superseded.
2. **NFR-6 evidence (R-603, CR-607).** (Replaced by D-027 item 2: failing `dotnet` shim; `PATH` is not stripped.)
3. **`--resume-from xml` (R-604).** It validates the user's XML (D-018) and builds the SNG from it **unchanged** (the XML is never overwritten). `arrangement.regen.xml` and `notes.mid` are re-emitted from the parsed notes with the production function `a2rs.arrangement.parse_fretnotes(xml: Path) -> list[FretNote]`; T-024 compares the frozen helper `read_fretnotes(original)` with `read_fretnotes(arrangement.regen.xml)` (two independent readers). D-025 item 2's "re-emits `arrangement.xml`" is superseded.
4. **`--review` and stage behaviour (R-605, R-613).** Every frozen pipeline test of S-018/S-019 (T-023, T-024, T-051, T-071, T-072b) passes `--review`; no frozen test relies on "stops after `validate`". `--review` also writes `notes.json` and `report.json` (no `package` key), besides `notes.mid`, `arrangement.xml`, `pianoroll.png`.
5. **T-075 (R-606, CR-603).** T-075a = function-level (`package.ids.load_or_draw`, `meta.dlc_key`; S-022 evidence); T-075b = CLI-level (`--new-ids`, same-work-dir rebuild; S-025 evidence). Counts: 54 base IDs, 58 with variants (unit 17, integration 9, package/oracle 16, operational/security/perf 12, benchmark 4).
6. **S-005 records (R-607, CR-608).** S-005 commits `research/spikes/S13-fixtures/` (`fixture_facts.py`, `loudness.py` and their outputs) in addition to `research/spikes/S13-bwv0573/`; S-003 copies the derived values into hashed `tests/fixtures/generated/fixture_facts.json` and `loudness.json`, and T-026/T-069 read those copies.
7. **Verify checks (R-609).** `toc`: TOC decrypts, per-block decompression within the 512 MB cap (an over-cap entry fails this check; `VerifyError` is only for unreadable input); `entries`: aggregate graph, manifest and entry list agree (T-061/T-062); `sng_counts`, `lengths`, `note_times`: SNG vs XML (T-063/T-064; arrangement name and tuning from the manifest); `banks`: DIDX/HIRC/IDs (T-077); `key`: DLC key consistency. Without `--xml` the XML-dependent checks report `passed=true, detail="skipped: no xml"`. T-053c's "refuses" = the `toc` check fails.
8. **FROZEN header scope (R-610, CR-614).** The header is added to `tests/**/*.py` (`#`) and `tools/crosscheck/check.js` (`//`) only; every other frozen file (JSON, XML, XSD, SNG, BNK, WEM, `.sha256`) is hashed as is. The hash list names `tests/conftest.py`, `tests/helpers/**`, `tools/crosscheck/check.js` and the generated fixtures.
9. **`A2RS_PARAMS_PATH` (R-611).** Recorded as provenance key `params_path` (null when unset), not in `cli`.
10. **CI installs (R-612, CR-615).** `requirements-bench.lock` is compiled with `--universal`; `[tool.pytest.ini_options] pythonpath = ["."]` is set in `pyproject.toml` (S-004).
11. **Pipeline verify stage (CR-602).** S-025 depends on S-024; S-025 adds the `verify` stage after `package` (failure → exit 14, package kept, flagged in `report.json`).
12. **T-077 hash (CR-604).** S-003 reads `SoundBank.fs`/`AttributesCreation.fs` in `refs/` and writes `tests/helpers/wwise_hash.py` (independent re-implementation of the event-name hash, `Play_<DLCKey>` as the F# source forms it); it is cross-checked against both `flat_guitar` oracle BNKs (D-027 item 6) before the freeze. "S-022 confirms" is deleted.
13. **T-068 contract (CR-605).** The Python job writes `crosscheck/<case>.psarc` and `crosscheck/<case>.sng.expected` (decrypted SNG extracted with the vendored reader); `node tools/crosscheck/check.js <psarc> <expected.sng> <entries.json>` exits 0/1, comparing the psarcjs entry list with `tests/expected/psarc_entries_*.json` and the extracted SNG byte for byte.
14. **Tone and package helpers (CR-606, CR-613).** `a2rs.arrangement.default_tone(instrument: str, dlc_key: str) -> dict` and `write_tone(path: Path, tone: dict) -> None` (T-029 calls `default_tone`); `a2rs.package.appid.create() -> str` and `a2rs.package.toolkit.create(project: Project) -> str` (T-074 calls them).
15. **Cache (CR-612).** The transcription cache is the work dir (`model_output.npz`); T-071's separate fresh work dirs are the whole mechanism; "cache disabled" is deleted.
16. **Tuning set (CR-616).** The GuitarSet tuning set is all 358 processed excerpts; the in-training upper bound is therefore tuned-on data and the report says so.
17. **Float tolerance (CR-618).** `chords.group` compares gaps with a tolerance of 1e-9 s (`gap <= window + 1e-9`).
18. **MIDI writer (CR-620):** `mido` (D-004). **Waivers (CR-621):** `SECURITY.md` section "Waivers" has lines `WAIVER <ID> <severity> <reason>`, parsed by `scripts/audit_waivers.py` into `pip-audit --ignore-vuln` arguments; S-024 creates `SECURITY.md` with an empty list and S-032 completes it.
19. **Schemas (CR-611, R-608).** SCHEMAS.md carries D-025 item 17 and the `notes.json` time base; `final_runs.log` columns: `n, utc, benchmark_commit, params_sha256, datasets_sha256, instrument, f1_micro`; the default-parameter F1 is a field of `benchmark.json`, not a row.

## D-027 v3.7 clarifications (response to independent run 7; wins over D-026 and earlier text)
1. **Register reconciliation (R-701).** `premortem/RISK_REGISTER.md` statuses are updated from the reports: `mitigated (confirmed in run N)` where a run's "Confirmation" section lists the row (run 5: R-101..R-109, R-111, R-112, R-117, R-133, R-134, R-137, R-144, R-201..R-206, R-301..R-306, R-401..R-411, R-413..R-417, R-419; run 6: R-501, R-502, R-504, R-505, R-506, R-509..R-511, R-513, R-514; run 7: R-601, R-602, R-604 (design; residual R-704), R-605..R-607, R-609..R-613). R-005 is `superseded (R-106, R-107)`. **R-001 (in-game failure; closed only by G-002) and R-003 (Wwise availability; closed only by human hosts) are `open — gate-dependent`**: S-002 cannot confirm them by review, so they need a human decision (accept as gate-dependent for S-002's done-when, or keep S-002 open). They are listed to the human by name; the agent does not accept them itself.
2. **CI (R-702, CR-722).** D-026 item 2 and D-025 item 12's PATH rule are replaced: the `tests` job puts a **failing `dotnet` shim** (a script that appends a line to `$RUNNER_TEMP/dotnet-shim.log` and exits 127) first on `PATH`, runs pytest, then asserts the shim log is empty (NFR-6 evidence). `PATH` is never stripped. The job's condition is `hashFiles('tests/test_*.py') != ''` and it also tolerates pytest exit code 5 (no tests collected). The bench lock is compiled with `--universal` and `-c requirements-linux.lock`; S-004 runs `uv pip install --dry-run` of runtime + dev + bench locks on each OS and, if a pin conflicts, records the conflict in `plan/ENVIRONMENT.md` and installs the bench lock in a separate venv (the `datasets` tests run there).
3. **`check.js` contract (R-703).** Usage: `node tools/crosscheck/check.js <psarc> <expected.sng> <entries.json> [--sub name=value]...`; one `--sub` per placeholder that occurs in `entries.json` (`key`, `arr`, `fileid`, `mainbank`, `previewbank`); the Python job reads the placeholders from `entries.json` and supplies every one. The SNG layer compared is the **decrypted, zlib-inflated payload** that psarcjs `extractFile(i, out, true)` yields; S-003 dry-runs `check.js` against the S6 spike's reference `.psarc` (`research/spikes/S6-psarcjs-crosscheck/`) and records the layer actually returned in `research/spikes/S6-psarcjs-crosscheck/LAYER.md`; if it differs, S-003 adjusts the script **before** the freeze and S-024 writes `.sng.expected` in that layer using the vendored reader.
4. **`parse_fretnotes` (R-704, CR-703).** `a2rs.arrangement.parse_arrangement(xml: Path) -> ParsedXml` (`groups: list[list[FretNote]]` — each `<chord>` is one group, each single `<note>` is its own group; `grid: BeatGrid` from the XML `ebeats` (downbeats where `measure >= 0`); `song_length: float`; `tuning`, `capo`) is what `--resume-from xml` feeds to `arrangement.build`; `parse_fretnotes(xml)` is the flattened list of `parse_arrangement(xml).groups`. MIDI = the inverse of the D-008 fret assignment (open-string MIDI of the instrument, from `pathBass`/`pathLead`/`pathRhythm`, plus the `<tuning>` offsets, plus `fret`, with the capo rule of D-008). `sustain` absent or 0 → `offset = onset + 0.05 s`; `velocity = 0.8`; `bend_cents = []`; `ignore="1"` notes are kept. Chord notes come from the chord template of the `<chord>`'s `chordId`.
5. **Stale text edited in place (R-705).** D-007 bass suppression → BLOCKED rule (D-025 item 3); SCHEMAS notes.json time base; D-024 item 16 "cache disabled" deleted; D-025 items 2 and 3 and D-013 resume/review text, D-012 final_runs wording, PLAN S-018 header, SPEC T-024 row, SPEC.md v3.3 count (16, total 58), and the default-parameter F1 name are corrected (see also items 17-18).
6. **T-077 (R-706).** Main bank: HIRC event ID = `wwise_hash("Play_<DLCKey>")`; preview bank: the preview event name exactly as `SoundBank.fs` forms it. `tests/helpers/wwise_hash.py` is cross-checked against **both** BNKs of the `flat_guitar` oracle before the freeze.
7. **`loudness.json` (R-707).** `{"wav": {"L": float, "volume": float}, "ogg": {...}, "flac": {...}}` with `volume = round_half_away(-16 - L, 1)`; T-069 compares against `volume`.
8. **FROZEN header and hashing (R-708, MC-707..709).** S-005 writes the FROZEN header into `tests/fixtures/make_oracle_xml.py` **before** running it (GENERATOR.md records the hash of the headed file). The frozen set is exactly: `tests/**/*.py`, `tests/conftest.py`, `tests/helpers/**`, `tools/crosscheck/check.js` (`//` header), the generated fixtures and the JSON/XML/SNG/BNK/WEM/`.sha256` data. `scripts/benchmark.py` and `scripts/wwise_selftest.py` are **not frozen**: S-003 writes them as stubs, later steps (S-010, S-023) own them, and they carry no header and are not hashed. S-003 Inputs add `refs/` (re-run `scripts/fetch_refs.sh` if missing).
9. **T-078 exit codes (R-709, CR-707).** The T-078 row adds: with `WWISEROOT` empty, `A2RS_WWISE_SEARCH=none` and no `--audio-wem`, `a2rs build` exits 11; with a failing fake console it exits 12; a corrupted package at the verify stage exits 14. S-025's evidence line reads "T-078 (exit codes 11, 12, 14)"; T-050 stays library-level.
10. **Oracle inputs (CR-701).** All eight XMLs live at `tests/oracle/xml/<case>.xml` (upstream ones copied byte-for-byte, generated ones after `Load → Save` normalisation). `project.json` string paths are repo-root-relative. Per-case WEM: `fix_*` cases need none; `flat_guitar`, `flat_bass`, `flat_capo2` use `tests/fixtures/rsnet/src/Rocksmith2014.Audio/Wwise/` WEMs as listed in `tests/fixtures/rsnet/PATHS.md`, `songLength` from the XML.
11. **`ids.json` (CR-702).** The work-dir `ids.json` adds `"dlc_key": str`. Reuse only if `dlc_key` matches and `new_ids` is False; otherwise draw and overwrite. Oracle `ids.json` files may omit `dlc_key` (`project_loader` ignores it).
12. **Lead-in vs grid (CR-704).** `beats.grid` with `--bpm` never extends backwards (grid from `first_beat`); `pipeline.apply_lead_in` first extends the supplied grid backwards to time 0 using its first IBI if `b0 >= IBI` (idempotent), then evaluates the lead-in condition. D-006 step 5's "both ends" applies to the detection path only.
13. **T-070 fixture (CR-705).** `make_fixtures.py` builds the 240 s fixture at 120 bpm, instrument guitar, `--bpm 120 --first-beat 0`, first note at 4.0 s or later, density 2-6 notes/s (below the 25 notes/s QualityError), seeded; phase 2 passes `--events-json` = phase 1's `work/<slug>/events_raw.json`.
14. **Naming and counts (CR-708, CR-709).** `benchmark.json` carries `guitar.heldout.f1_default_params` and `bass.f1_default_params` (= `f1`); `default_params_f1` is deleted. The run count of `final_runs` = the number of distinct `n`; `results.yml` requires the distinct `n` of `final_runs.log` to equal that of `final_runs.json`; T-040 checks exactly that.
15. **`report.json` (CR-710).** `package.verify_ok: bool` and `package.verify_failed: [check id]` are added to SCHEMAS (`T-072b` key list includes them).
16. **T-023 length (CR-711).** Fixture length is 20 bars (40 s) at 120 bpm: onsets on the 0.5 s grid from 4.0 s, ≥ 60 notes, last note ending before 40.0 s (a second voice may share a grid slot to reach 60). The 16-bar minimum of D-026 item 1 is superseded.
17. **WEM sample count (CR-712).** S-005 Action 6 records the chunk and byte offset of the sample count (verified on `BWV0573_wwise.wem` and `BWV0573.wem`); `make_stub_wem.py` writes the same field; one reader serves both.
18. **Defaults and bases (CR-713..715).** Defaults: title = filename stem with `_`/`-` replaced by spaces, artist = `Unknown`, album = `a2rs`. `--preview-start` is in **stem seconds** (default 25 % of the stem duration, clamped); the pipeline adds the lead-in pad P for the chart/manifest `PreviewStartTime`; in `--audio-wem` mode P = 0 and the excerpt is taken from the WEM's decoded audio only if `--preview-wem` is absent (otherwise the preview WEM is reused). `audio_sha256` = SHA-256 of the input file bytes.
19. **basic-pitch backend probe (CR-716).** One probe, in D-014: suffix of the model file loaded by `basic_pitch` (`.onnx`→`onnx`, `.tflite`→`tflite`, `saved_model`→`tensorflow`, `.mlpackage`→`coreml`), used by `provenance.collect`, `results/env.json` and S-004.
20. **Ownership (CR-717).** S-019 no longer owns `ids.json` reuse (S-022 `ids.py` and S-025 do). S-011 creates `a2rs/io.py` with `atomic_write`; the clause "S-018 may write with plain `open`" is deleted.
21. **Schemas (CR-718, CR-719).** `schema_version` is required in every JSON whose definition in SCHEMAS lists it; files whose definition has none (`e2e.json`, `env.json`, `ids.json`, `perf.json`, `t023_thresholds.json`, `fixture_facts.json`, `loudness.json`, `volatile_fields.json`, oracle JSON) are exempt. `Meta.builder_version` default is `"a2rs <version>"` with `<version>` from `importlib.metadata.version("a2rs")` (D-002 block corrected).
22. **Work-dir layout (CR-720).** Adds `tone.json`, `main.wem`, `preview.wem`, `preview.wav`, `arrangement.regen.xml`, `ids.json`. `pipeline.run` with `--review` returns the path of `arrangement.xml`; otherwise the `_p.psarc` path.
23. **Structural mode (CR-721).** If oracle mode is `structural`: T-061 entries come from `tests/expected/psarc_entries_*.json` built from the historic package listing in `tests/fixtures/rsnet/PATHS.md`; T-066/T-073 use per-case `ids.json` drawn by S-005 plus inputs only; T-067 iterates the structural case list in `tests/oracle/structural_cases.json`.
24. **Paths and counts (MC-701..706).** D-026 item 6 refers to `research/spikes/S13-bwv0573/`; S-020 Outputs add `a2rs/_vendor/PATCHES.md` (the "PATCHES.md" of D-002/S-020); counts are 54 base / 58 lettered (17/9/16/12/4); `.checkpoints/state.json` records premortem.rounds and coldread.passes = the number of independent runs done.

## D-028 v3.8 clarifications (human decisions of 2026-12-05 and run 8; wins over D-027 and earlier text)
1. **Human decisions (DEV-014, R-801 …).** (a) A ninth independent run is authorised (cap 9). (b) R-001 (in-game failure, closed by G-002) and R-003 (Wwise availability, closed by a human host) stay gate-dependent; the human accepts that S-002's done-when does not wait for them (register status `accepted (human, gate-dependent)`). (c) Oracles are generated in GitHub CI (item 2). (d) No redistribution of third-party assets; the project is Apache-2.0 (item 3). (e) Wwise host: needed from S-023 (item 4). (f) The old v2 review branch is retired (item 5).
2. **S-005 runs in GitHub CI.** S-005 has two parts. **S-005a (agent):** fixture fetch script, `tests/fixtures/make_oracle_xml.py`, `tools/gen_oracles/` (harness, `packages.lock.json`, `extract_ids.py`) and `.github/workflows/oracles.yml`; the harness is reviewed by a fresh agent before it runs. **S-005b (run):** `oracles.yml` (`workflow_dispatch` only; `ubuntu-latest`; `actions/setup-dotnet` with the exact 10.0.x SDK; `dotnet restore --locked-mode`; the harness runs twice, the second in a fresh process at least 61 s later; uploads artifact `oracles` with both runs). The agent starts it with `gh workflow run oracles.yml` if its token has workflow scope, otherwise the human presses "Run workflow"; the agent downloads the artifact (`gh run download`) into `tests/oracle/**`, writes `GENERATOR.md` (run ID, commit, SDK version, hashes), the manifests, and does the sanity checks. This workflow is not the `tests` job: product CI and NFR-6 are unaffected. If the CI run cannot produce oracles, S-005 is BLOCKED(human), and `structural` mode (item 14) remains the human's choice.
3. **No redistribution; licence.** a2rs is Apache-2.0 (`LICENSE`, copied from the retired v2 branch; `pyproject.toml` `license = "Apache-2.0"`; S-004 Outputs add `LICENSE`, `NOTICE`). **Third-party input assets are never committed and never shipped in the wheel:** Rocksmith2014.NET fixtures (XML, SNG, PSARC, WEM, WAV/OGG/FLAC, PNG, BNK, `.flat`, Wwise project zips) and BWV0573. `scripts/fetch_refs.sh` fetches them at the pinned commit into git-ignored `tests/fixtures/rsnet/` and `refs/`, and checks the committed `tests/fixtures/rsnet/MANIFEST.sha256` (hashes only); CI runs it before tests. **Runtime assets** the packager needs (`rsenumerable_{root,song}.flat`, `wwise20{19,21,22,23}.zip`) are fetched by `a2rs fetch-assets` (pinned URL + SHA-256) into `A2RS_ASSET_DIR` (default: the user data dir); `a2rs.assets.path(name)` raises `InputError` (exit 2, "run `a2rs fetch-assets`") when one is missing; `a2rs/_vendor/res/` and `a2rs/_vendor/wwise_templates/` are not committed. **Allowed and committed:** our own code, vendored/ported **MIT code** (Python ports of 0x0L/rocksmith and Rocksmith2014.NET, with their licence files and a `NOTICE` entry), our own generated XML, our own stub WEMs, and derived test vectors (SNG/BNK/xblock/JSON outputs of running the upstream code on our inputs or on the fetched upstream XML), attributed in `NOTICE`. Oracle **package** cases embed **our stub WEMs** (`make_stub_wem.py`, deterministic, 42.48 s), never BWV0573. The step owners: S-004 (`scripts/fetch_refs.sh`, `scripts/fetch_assets.py`, `LICENSE`, `NOTICE`), S-021 (`a2rs/assets.py`), S-025 (`a2rs fetch-assets` subcommand). T-078 adds: with `A2RS_ASSET_DIR` empty the build exits 2.
4. **Wwise host timing.** Nothing before S-023 needs Wwise (the `--audio-wem` path and stub WEMs cover S-004..S-022 and S-025). The human arranges a Windows host with Wwise (version matching the templates) **after S-018 is green and before S-023 starts**; G-002 additionally needs a Rocksmith 2014 PC install.
5. **v2 branch retired.** Tag `archive/plan-v2-20260923` on its tip, make `review/plan-v3` the default branch, delete `review/plan-v2-20260923T200925Z`. `LICENSE` is carried over; a new short `README.md` replaces its README.
6. **Register (R-801, CR-803).** `R-009`, `R-011`, `R-012`: `mitigated (confirmed in run 8)`; `R-503`: `superseded by R-601`; `R-005`: `superseded by D-020`; R-001 and R-003: `accepted (human, gate-dependent)`; R-702, R-704, R-706, R-707, R-708, R-709: `mitigated (confirmed in run 8)`. PROTOCOL's status list is `open`, `residual`, `mitigated … awaiting independent confirmation`, `mitigated (confirmed in run N)`, `superseded by <id>`, `accepted (human[, gate-dependent])`.
7. **Step text (R-802, CR-806, CR-812, CR-813, CR-824).** S-003, S-005, S-018, S-019, S-013, S-025 and S-023 text is edited in place to carry D-027/D-028 (dry-run action, LAYER.md output, `--review`/`notes.json` in S-018, `verify` stage and exit codes 10-14 in S-025, "D-006 in full" in S-013). Manifest paths are repo-root-relative and every manifest check runs from the repo root.
8. **`check.js` dry-run (R-803, CR-807).** Input `tests/fixtures/rsnet/tests/Rocksmith2014.PSARC.Tests/test_p.psarc` (fetched; PATHS.md `psarc_test_p`); expected SNG = decrypt + inflate with the upstream reader in `refs/rocksmith`; `entries.json` is derived from the psarcjs listing of that archive (no placeholders); `check.js` must exit 0, and exit 1 after one byte is flipped. Setup: `npm install --ignore-scripts psarcjs@1.3.2` with the native-module stub of S6. Everything is recorded in `research/spikes/S6-psarcjs-crosscheck/LAYER.md`.
9. **Structural mode refines D-020 (R-804, CR-821 excepted).** In structural mode T-066 and T-073 compare with the historic `IntegrationTests/psarc/test_p.psarc` BNK/xblock using IDs parsed from that BNK; T-061 entries are the listing of that archive (S-005 writes `psarc_entries_*.json` from it); S-005 writes `tests/oracle/structural_cases.json` (list of case names). D-027 item 23 is superseded.
10. **Frozen set and manifests (R-805, MC-809, MC-810).** The frozen set = every file under `tests/` except `tests/FROZEN_MANIFEST.sha256`, plus `tools/crosscheck/check.js`. `freeze.yml` also runs `sha256sum -c` on `tests/oracle/ORACLE_MANIFEST.sha256` and `tests/fixtures/rsnet/MANIFEST.sha256` (after `scripts/fetch_refs.sh`). `scripts/benchmark.py` is owned by S-010 and `scripts/wwise_selftest.py` by S-023; neither is frozen (D-025 item 18's header/hash clause is superseded).
11. **CI details (R-807, CR-818).** The shim assertion runs with `if: always()`. The job condition is `hashFiles('tests/**/test_*.py') != ''`. On Windows the shim cannot intercept `dotnet.exe`, so NFR-6 evidence there is a static check (`scripts/check_no_dotnet.py`: no `dotnet` string in `a2rs/**`, `pyproject.toml`, `requirements-*.lock`); the shim log is evidence on Linux and macOS. Test layout: `tests/test_T<nnn>_<slug>.py`, one file per base T-ID, lettered variants are functions `test_T<nnn><letter>_…`; S-010's step selection uses `pytest -k` on the T-IDs of steps whose checkpoint is `done`.
12. **T-078 exit 14 (R-808).** T-078 calls `pipeline.run` with a `fault_hook` that, at `verify:start`, flips one byte of the SNG entry in `out/<name>_p.psarc`. `pipeline.run` then writes `report.json` (`package.verify_ok = false`) and raises `VerifyError` (exit 14); `cli.main` maps it. The package is kept.
13. **`ParsedXml` (R-809).** Added to D-002 types: `ParsedXml(groups, grid, song_length, tuning, capo)`. All times are chart time; `grid.lead_in` is 0.0; `arrangement.build` never re-applies the lead-in. The regenerated `notes.mid` is converted to original-audio time by subtracting `report.json lead_in.pad_s` (D-025 item 2).
14. **T-023 / T-025 fixtures (R-810, CR-810).** T-023 notes: onsets 4.0, 4.5, …, 39.5 s (72 notes, length 0.4 s, monophonic, no second voice; `U` is measured on these). T-025 events: onsets 4.0 … 40.0 s inclusive (73 notes, last end 40.4 s). D-026 item 1's "same generator rule" and D-027 item 16's second-voice clause are deleted.
15. **Stale text (R-811, CR-801, CR-802, MC-801..803).** Precedence is D-028 > D-027 > D-026 > D-025 > D-024 > D-023 > earlier text in HANDOFF, PROTOCOL, PLAN. The cap is 9 (DEV-014); `round-16` = run 8.
16. **Lead-in (CR-808, MC-806).** `apply_lead_in` is `a2rs.pipeline.apply_lead_in`; it extends a supplied grid backwards when `b0 >= IBI` (idempotent). `BeatGrid.beats` covers the audio from `first_beat` (from time 0 only on the detection path).
17. **Preview rule (CR-805, MC-808).** `--audio-wem` without `--audio-wem-preview`: reuse the main WEM with a warning; `PreviewStartTime` = `--preview-start` (stem seconds, P = 0). "Decoded audio" and `--preview-wem` are deleted. The 25 % default applies to the song length (stem duration + P).
18. **Signatures (CR-811, CR-820).** `package.build(ids=None)` draws fresh ids and never reuses (the pipeline reuses through `ids.load_or_draw`, which returns `(ids, persistent_id, master_id)`). `showlights.create(xml: Path, seed: int) -> str` (seed = `RunArgs.seed`, default 0). `PackageError` (13) is raised for template/asset errors, ID collisions, DDS/BNK build failure and aggregate-graph failure.
19. **Strum algorithm (CR-816).** Look-ahead first: from the first unassigned onset, take the longest run of consecutive onsets with gaps ≤ 0.040 s, span ≤ `strum_max` and length ≥ 3; if found it is one cluster (capped at `max_notes`, overflow starts a new group). Otherwise the 30 ms chaining rule applies.
20. **Tuning-grid fallback (CR-817).** If the D-012 budget is exceeded, the 27-config grid is reduced to 12: `frame_threshold = 0.3` with all nine onset × minimum-length pairs, i.e. (0.4/0.5/0.6) × (40/58/80) ms, plus `(0.5, 0.2, 58)`, `(0.5, 0.4, 58)` and `(0.4, 0.4, 58)`. The list is fixed here, before G-001.
21. **R7 (CR-814).** Any advisory in a runtime or dev lock: upgrade within the lock if compatible, else add a waiver; escalate only high/critical.
22. **Defaults (CR-815, CR-822).** Defaults: title = filename stem with `_`/`-` as spaces, artist `Unknown`, album `a2rs` (D-011, A-012). DLC key = `A2R` + artist part + title part (each upper-cased, padded with `X` to exactly 5) + the first 8 hex characters of `audio_sha256`, upper-cased: always 21 characters.
23. **File formats (CR-819).** `PATHS.md` = a Markdown table `| logical | path |`, logical names being those used in plan text (`integration_project`, `psarc_test_p`, `fix_instrumental` …); `project.json` = `dataclasses.asdict(Project)` with repo-root-relative string paths; `structural_cases.json` = JSON list of case names; `scripts/wwise_selftest.py --wav X --out Y` exits 0/1.
24. **Backend probe (CR-821).** The D-027 item 19 probe lives in `a2rs/_backend.py` (created in S-004, no other dependencies); `a2rs/_build_info.json` is git-ignored; `lock_sha256` uses the lock of the current OS.
25. **Entry point (CR-823).** Steps absent from `.checkpoints/state.json` are `pending`; implementers start at S-004 once S-002 is done. The root `BLOCKED.md` is folded into DEVIATIONS.md (DEV-014) and removed. HANDOFF's reading order adds `plan/SCHEMAS.md`, `DEVIATIONS.md`, `plan/GATE_LOG.md`.

## D-029 v3.9 — plan accepted by the human; resolutions of the run-9 findings (wins over D-028 and earlier text)
1. **Acceptance (DEV-015).** On 2026-12-05 the human accepted the plan ("Accept the plan") with the run-9 cold-read (24 items) and mechanical (10 failures) findings still open, waiving S-002's "0 items / 0 failures" criteria. R-001 and R-003 remain `accepted (human, gate-dependent)`. All run-9 findings are resolved by items 2-12 or are implementation-time clarifications that follow the precedence rule (D-029 > D-028 > …); an implementer who finds a remaining conflict records it in DEVIATIONS.md and follows the highest-precedence text.
2. **Oracle workflow (CR-901, CR-902).** `oracles.yml` is committed on the default branch (now `review/plan-v3`; S-005a pushes it there before `gh workflow run`). If the token lacks `workflow` scope the human pushes or approves it. `tools/gen_oracles/packages.lock.json` is produced by the first CI run (`dotnet restore` without `--locked-mode`, uploaded as an artifact, committed); later runs use `--locked-mode`. The agent iterates on harness compile errors for at most 3 CI runs, then S-005 is BLOCKED(human).
3. **Stub WEM (CR-903, R-902).** `tests/fixtures/make_stub_wem.py` is written in **S-005a** (S-003 only uses it). Deterministic bytes (fixed header, 72 000 zero bytes of data, 42.48 s); the same file is run by `oracles.yml` and by the tests; its output path is `tests/fixtures/generated/stub_42.48.wem` (committed; our own data) and `project.json` refers to it.
4. **Third-party XML, resources, templates (CR-904, CR-906, R-901, R-904).** Nothing from upstream is committed: the four upstream `fix_*` XMLs are fetched into `tests/fixtures/rsnet/` (git-ignored) and read from there; only the four **generated** XMLs live in `tests/oracle/xml/`. Our own default tone JSONs are committed at `a2rs/data/tones/{guitar,bass}.json` (S-017). `a2rs/_vendor/res/` and `a2rs/_vendor/wwise_templates/` are not committed; S-022/S-023 Outputs referring to them mean "resolved through `a2rs.assets.path`". Album art is generated by a2rs (no upstream `cover.png` in oracle inputs).
5. **Asset fetching (CR-905, R-903).** `scripts/assets.json` (name, URL at the pinned upstream commit, SHA-256) is written by S-004 and read by `scripts/fetch_assets.py` and `a2rs.assets` (created in **S-021**, which also adds the `a2rs fetch-assets` subcommand; S-025 only reuses it). Default asset directory = `platformdirs.user_data_dir("a2rs")/assets`; `A2RS_ASSET_DIR` overrides. A missing asset exits 2 (`InputError`); a hash mismatch exits 13 (`PackageError`). The CI `tests` job runs `scripts/fetch_refs.sh` and `python scripts/fetch_assets.py` before pytest, with `A2RS_ASSET_DIR` set to a job-local directory.
6. **Frozen set (CR-907, R-905, MC-909, MC-910).** The frozen set = git-tracked files under `tests/` except `tests/SPEC.md` and `tests/FROZEN_MANIFEST.sha256`, plus `tools/crosscheck/check.js`; git-ignored, fetched and cache files are not frozen. `tests/fixtures/rsnet/PATHS.md`, `MANIFEST.md` and `MANIFEST.sha256` are frozen. `.gitignore` ignores `tests/fixtures/rsnet/**` except those three files, `refs/`, `work/`, `out/`, `__pycache__/`, `.pytest_cache/`.
7. **T-013 (CR-908).** The fret-assignment search is exact (branch-and-bound over the string/fret candidates, with the path-dependent centroid evaluated along the path) for groups of at most 8 notes and beam search (width 64) above; T-013 checks optimality against exhaustive search for at most 6 notes.
8. **T-019 (R-906).** The strum look-ahead keeps the strict monotone-string/pitch condition; a non-monotone run is not a strum.
9. **Wheel test (R-907).** S-033's consistency step and the `release` job build the wheel, install it in a clean venv without `refs/` and without the repo, run `a2rs --version` and a stub-WEM build (`--audio-wem`, assets from `A2RS_ASSET_DIR`), and check that `params.json` and the MIT licence files are in the wheel.
10. **Outputs bookkeeping (MC-901..908).** S-005a and S-005b are the two parts of S-005 (one step ID, S-005). Added to Outputs: S-004: `scripts/fetch_assets.py`, `scripts/assets.json`, `scripts/check_no_dotnet.py`, `NOTICE`, `LICENSE`, `a2rs/_backend.py`; S-021: `a2rs/assets.py`. `a2rs.assets.path(name: str) -> Path` is added to the D-002 table.
11. **Register.** R-701 and R-801: `mitigated (confirmed in run 9)` (run 9 confirms both). R-005: `superseded by R-106`. R-901..R-907 (Medium/Low): `mitigated in v3.9 — awaiting independent confirmation` (not Critical/High; they do not hold S-002 open).
12. **Branches and tags.** The proxy refuses tag pushes, so `plan-frozen` and `archive-plan-v2-20260923` are **branches** at the same commits (`git branch`), not tags. `impl/main` is created from `plan-frozen` when implementation starts.
