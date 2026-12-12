"""a2rs.pipeline — end-to-end build pipeline (S-018; stages per D-023 item 13).

Wires load → transcribe → clean → beats → lead_in (D-006a) → fretmap →
arrangement → validate, writing `arrangement.xml`; with `--review` also
`notes.mid`, `pianoroll.png`, `notes.json` and `report.json` (D-026 item 4).
Pre-S-025 a run stops after `validate`, exits 0 and warns "post-XML stages not
built" (D-025 item 2).  Resume/review state, atomic writes and the post-XML
stages are S-019/S-025.
"""

from __future__ import annotations

import hashlib
import json
import math
import re
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Literal

from . import arrangement, audio, beats, chords, clean, fretmap, meta, validate
from .errors import (
    A2RSError, InputError, NoNotesError, PackageError, QualityError, RangeError,
    ValidationError, VerifyError,
)
from .io import atomic_write as io_atomic_write
from .params import load as load_params
from .provenance import collect as provenance_collect
from .types import BeatGrid, FretNote, FretResult, LeadIn, Meta, NoteEvent


@dataclass(frozen=True)
class RunArgs:
    """Frozen dataclass mirroring D-011 (field names = flag names with `_`; D-025 item 16)."""

    stem: Path
    instrument: str
    tuning: str | tuple[int, ...] = "E"
    capo: int = 0
    max_fret: int = 22
    bpm: float | None = None
    first_beat: float | None = None
    time_signature: tuple[int, int] = (4, 4)
    auto_tuning: bool = False
    strict: bool = False
    force: bool = False
    artist: str | None = None
    title: str | None = None
    album: str | None = None
    year: int | None = None
    art: Path | None = None
    dlc_key: str | None = None
    preview_start: float | None = None
    audio_wem: Path | None = None
    audio_length: float | None = None
    audio_wem_preview: Path | None = None
    audio_offset: float = 0.0
    drop_early_notes: bool = False
    wwise_timeout: int = 600
    new_ids: bool = False
    review: bool = False
    resume_from: str | None = None
    events_json: Path | None = None
    out: Path = Path("out")
    work: Path | None = None
    seed: int = 0


def _slug(args: RunArgs) -> str:
    name = args.title if args.title else Path(args.stem).stem
    s = re.sub(r"[^a-z0-9_]+", "_", name.lower())
    s = s.strip("_")[:40]
    return s or "untitled"


def _ibi(beats_: tuple[float, ...]) -> float:
    if len(beats_) < 2:
        return 0.5
    deltas = sorted(b - a for a, b in zip(beats_, beats_[1:]))
    return deltas[len(deltas) // 2]


def _extend_grid_backwards(grid: BeatGrid, pad_s: float) -> BeatGrid:
    """Shift every beat by pad_s and re-extend over [0, pad_s + b0) with the same phase."""
    beats_ = list(grid.beats)
    ibi = _ibi(grid.beats)
    phase = beats_[0] - math.floor(beats_[0] / ibi) * ibi
    bar = ibi * grid.ts[0]
    dphase = beats_[grid.downbeats[0]] - math.floor(beats_[grid.downbeats[0]] / bar) * bar if grid.downbeats else phase
    ext = []
    t = phase
    while t < beats_[0] + pad_s - 1e-9:
        if t > -1e-9:
            ext.append(round(t, 6))
        t += ibi
    new_beats = sorted(round(b + pad_s, 6) for b in beats_)
    all_beats = sorted(set(ext + new_beats))
    down = tuple(
        i for i, b in enumerate(all_beats)
        if abs((b - dphase) - round((b - dphase) / bar) * bar) < 1e-4
    )
    return BeatGrid(beats=tuple(all_beats), downbeats=down, ts=grid.ts,
                    unsteady=grid.unsteady, lead_in=pad_s)


def _condition_holds(grid: BeatGrid, t0: float) -> bool:
    """D-006a: some downbeat D satisfies b0 + bar <= D <= t0."""
    if not grid.beats or not grid.downbeats:
        return True
    bar = _ibi(grid.beats) * grid.ts[0]
    b0 = grid.beats[0]
    return any(b0 + bar - 1e-9 <= grid.beats[d] <= t0 + 1e-9 for d in grid.downbeats)


def apply_lead_in(
    grid: BeatGrid,
    events: list[NoteEvent],
    audio_mode: Literal["wwise", "wem"],
    audio_offset: float = 0.0,
    drop_early: bool = False,
) -> LeadIn:
    """D-006a / D-024 item 3; pure function (T-027)."""
    bar = _ibi(grid.beats) * grid.ts[0]
    b0 = grid.beats[0] if grid.beats else 0.0

    def shift(evts: list[NoteEvent], dt: float) -> list[NoteEvent]:
        return [NoteEvent(onset=e.onset + dt, offset=e.offset + dt, midi=e.midi,
                          velocity=e.velocity, bend_cents=e.bend_cents) for e in evts]

    if audio_mode == "wwise":
        t0 = min((e.onset for e in events), default=None)
        if t0 is None or _condition_holds(grid, t0):
            return LeadIn(pad_s=0.0, offset_s=0.0, dropped_early=0, grid=grid, events=events)
        pad = bar
        new_grid = _extend_grid_backwards(grid, pad)
        while not _condition_holds(new_grid, t0 + pad):
            pad += bar
            new_grid = _extend_grid_backwards(grid, pad)
        return LeadIn(pad_s=round(pad, 6), offset_s=0.0, dropped_early=0,
                      grid=new_grid, events=shift(events, pad))

    # --audio-wem path: the audio cannot be padded.
    shifted = shift(events, audio_offset)
    t0 = min((e.onset for e in shifted), default=None)
    dropped = 0
    if t0 is None or _condition_holds(grid, t0):
        new_grid = _shift_grid(grid, audio_offset)
        return LeadIn(pad_s=0.0, offset_s=audio_offset, dropped_early=0,
                      grid=new_grid, events=shifted)
    if drop_early:
        # earliest valid t0: the first downbeat >= b0 + bar
        valid_t0 = min((grid.beats[d] for d in grid.downbeats
                        if grid.beats[d] >= b0 + bar - 1e-9), default=None)
        if valid_t0 is not None:
            kept = [e for e in shifted if e.onset >= valid_t0 - 1e-9]
            dropped = len(shifted) - len(kept)
            shifted = kept
            t0 = min((e.onset for e in shifted), default=None)
        if t0 is not None and _condition_holds(grid, t0):
            new_grid = _shift_grid(grid, audio_offset)
            return LeadIn(pad_s=0.0, offset_s=audio_offset, dropped_early=dropped,
                          grid=new_grid, events=shifted)
    need = b0 + bar - (t0 if t0 is not None else b0)
    raise InputError(
        "first note too early: pad the audio by ≥ "
        f"{max(need, 0.0):.3f} s and pass --audio-offset, or pass --drop-early-notes")


def _shift_grid(grid: BeatGrid, dt: float) -> BeatGrid:
    if dt == 0.0:
        return grid
    return BeatGrid(beats=tuple(round(b + dt, 6) for b in grid.beats),
                    downbeats=grid.downbeats, ts=grid.ts,
                    unsteady=grid.unsteady, lead_in=grid.lead_in)


def _clip_extend_grid(grid: BeatGrid, song_length: float) -> BeatGrid:
    """D-024 item 23: drop beats beyond songLength; extend up to songLength when shorter."""
    beats_ = [b for b in grid.beats if b <= song_length + 1e-6]
    down = tuple(i for i in grid.downbeats if i < len(beats_))
    if beats_:
        ibi = _ibi(tuple(beats_))
        while beats_[-1] < song_length - 1e-6:
            beats_.append(round(beats_[-1] + ibi, 6))
    return BeatGrid(beats=tuple(beats_), downbeats=down, ts=grid.ts,
                    unsteady=grid.unsteady, lead_in=grid.lead_in)


def _load_events_json(path: Path) -> list[NoteEvent]:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    events = []
    for e in data.get("events", []):
        events.append(NoteEvent(
            onset=float(e["onset"]), offset=float(e["offset"]), midi=int(e["midi"]),
            velocity=float(e.get("velocity", 0.6)),
            bend_cents=tuple(float(b) for b in e.get("bend_cents", [])),
        ))
    return events


def _write_notes_mid(path: Path, notes: list[FretNote], grid: BeatGrid, program: int) -> None:
    """notes.mid: post-lead-in FretNotes with the tempo map of the D-006 grid (D-024 item 29)."""
    import mido

    ticks_per_beat = 480
    mid = mido.MidiFile(ticks_per_beat=ticks_per_beat)
    track = mido.MidiTrack()
    mid.tracks.append(track)
    track.append(mido.MetaMessage("time_signature", numerator=grid.ts[0],
                                  denominator=grid.ts[1], time=0))
    track.append(mido.Message("program_change", program=program, time=0))

    # one tempo segment per beat interval (local bpm), so the MIDI tempo map is the grid.
    tempo_points: list[tuple[float, float]] = [(grid.beats[0], 60.0 / _ibi(grid.beats))]
    for a, b in zip(grid.beats, grid.beats[1:]):
        if b - a > 1e-9:
            tempo_points.append((b, 60.0 / (b - a)))

    def to_ticks(t: float) -> int:
        if t <= tempo_points[0][0]:
            return int(round((t - tempo_points[0][0]) * ticks_per_beat * tempo_points[0][1] / 60.0))
        ticks = 0.0
        for (t0, bpm0), (t1, _) in zip(tempo_points, tempo_points[1:]):
            if t < t1:
                return int(round(ticks + (t - t0) * ticks_per_beat * bpm0 / 60.0))
            ticks += (t1 - t0) * ticks_per_beat * bpm0 / 60.0
        t0, bpm0 = tempo_points[-1]
        return int(round(ticks + (t - t0) * ticks_per_beat * bpm0 / 60.0))

    for (t0, bpm0), (t1, _) in zip(tempo_points, tempo_points[1:]):
        track.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(bpm0), time=0))
    messages: list[tuple[int, int, mido.Message]] = []
    for fn in notes:
        on = to_ticks(fn.event.onset)
        off = to_ticks(fn.event.offset)
        pitch = max(0, min(127, fn.event.midi))
        vel = max(1, min(127, int(round(fn.event.velocity * 127))))
        messages.append((on, 0, mido.Message("note_on", note=pitch, velocity=vel, time=0)))
        messages.append((off, 1, mido.Message("note_off", note=pitch, velocity=64, time=0)))
    messages.sort(key=lambda m: (m[0], m[1]))
    last = 0
    for tick, _, msg in messages:
        msg.time = max(0, tick - last)
        last = tick
        track.append(msg)
    mid.save(str(path))


def _write_pianoroll(path: Path, notes: list[FretNote], song_length: float) -> None:
    """Piano-roll PNG of the chart (review artefact)."""
    from PIL import Image, ImageDraw

    w, h = 1200, 400
    img = Image.new("RGB", (w, h), "white")
    draw = ImageDraw.Draw(img)
    if not notes or song_length <= 0:
        img.save(path)
        return
    midis = [fn.event.midi for fn in notes]
    lo, hi = min(midis), max(midis)
    span = max(hi - lo, 1)

    def x(t: float) -> float:
        return 40 + (w - 60) * min(max(t / song_length, 0.0), 1.0)

    def y(m: int) -> float:
        return 20 + (h - 60) * (1 - (m - lo) / span)

    draw.rectangle([40, 20, w - 20, h - 40], outline="black")
    for fn in notes:
        x0, x1 = x(fn.event.onset), x(fn.event.offset)
        y0 = y(fn.event.midi)
        draw.rectangle([x0, y0 - 3, max(x1, x0 + 1), y0 + 3], fill="steelblue")
    for b in range(0, int(song_length) + 1):
        draw.line([x(b), 20, x(b), h - 40], fill="lightgray")
    img.save(path)


def _wem_duration(path: Path) -> float:
    """Read duration from the RIFF/WEM header.

    PCM uses data bytes / byte rate. Wwise's extended format instead carries a
    sample count in the fmt extension (the recorded layout used by the stub and
    real converter); its dummy data chunk is not the audio duration.
    """
    import struct

    data = Path(path).read_bytes()[:64 * 1024 * 1024]
    if data[:4] != b"RIFF":
        raise InputError(f"not a RIFF/WEM file: {path}")
    pos = 12
    byte_rate = None
    data_size = None
    sample_rate = None
    sample_count = None
    while pos + 8 <= len(data):
        cid, size = data[pos:pos + 4], struct.unpack("<I", data[pos + 4:pos + 8])[0]
        if cid == b"fmt " and size >= 16:
            payload = pos + 8
            _, _, sample_rate, byte_rate = struct.unpack("<HHII", data[payload:payload + 12])
            # fmt payload offset 24 in the recorded 66-byte Wwise layout
            # (absolute file offset 0x2C): u32 sample count.
            if size >= 28:
                sample_count = struct.unpack_from("<I", data, payload + 24)[0]
        elif cid == b"data":
            data_size = size
        pos += 8 + size + (size & 1)
    if sample_rate and sample_count:
        return sample_count / sample_rate
    if byte_rate and data_size:
        return data_size / byte_rate
    raise InputError(f"cannot read duration from WEM header: {path}")


def _ensure_private(d: Path) -> None:
    d.mkdir(parents=True, exist_ok=True)
    import os

    os.chmod(d, 0o700)  # T-053b: work dirs are private


def _resume_from_xml(args: RunArgs, work_root: Path) -> Path:
    """D-026 items 3-4: re-emit `arrangement.regen.xml` + `notes.mid` from the
    (possibly user-edited) `arrangement.xml`; the source XML is never touched."""
    xml_path = work_root / "arrangement.xml"
    if not xml_path.exists():
        raise InputError(f"--resume-from xml: {xml_path} not found")
    parsed = arrangement.parse_arrangement(xml_path)  # defusedxml (T-053b)
    artist = args.artist or "Unknown"
    title = args.title or "regen"
    m = Meta(artist=artist, title=title, album=args.album or "a2rs",
             year=args.year if args.year is not None else time.gmtime().tm_year,
             dlc_key=meta.dlc_key(artist, title, "", override=args.dlc_key),
             art=args.art, preview_start=args.preview_start or 0.0,
             arrangement_name="Bass" if args.instrument == "bass" else "Lead")
    regen = arrangement.build(parsed.groups, parsed.grid, parsed.tuning, parsed.capo,
                              m, parsed.song_length, max_fret=args.max_fret)
    regen_path = work_root / "arrangement.regen.xml"
    from lxml import etree as _et

    io_atomic_write(regen_path,
                    _et.tostring(regen, xml_declaration=True, encoding="utf-8"))
    fns = arrangement.parse_fretnotes(xml_path)
    _write_notes_mid(work_root / "notes.mid", sorted(fns, key=lambda f: f.event.onset),
                     parsed.grid, 33 if args.instrument == "bass" else 25)


def run(args: RunArgs, fault_hook: Callable[[str], None] | None = None) -> Path:
    """Whole build (D-002); pre-S-025 stops after validate (D-025 item 2).

    Returns the slug-relative artifact path so that two runs in different work
    dirs compare equal (T-051: `out == ref`).
    """
    hook = fault_hook or (lambda s: None)
    stage_times: list[dict[str, object]] = []

    if args.events_json and args.resume_from:
        raise InputError("--events-json and --resume-from are mutually exclusive")
    if args.instrument not in ("guitar", "bass"):
        raise InputError(f"--instrument must be guitar or bass, got {args.instrument!r}")

    slug = _slug(args)
    work_root = Path(args.work) if args.work else Path("work")

    if args.resume_from == "xml":
        # `--resume-from xml` addresses the work root directly: the slug cannot
        # be derived from a dummy stem, and T-024 reads/writes work-root paths.
        _ensure_private(work_root)
        _resume_from_xml(args, work_root)
        return Path(slug) / "arrangement.regen.xml"
    if args.resume_from not in (None, "transcribe"):
        raise InputError(f"--resume-from must be transcribe or xml, got {args.resume_from!r}")

    run_dir = work_root / slug
    _ensure_private(work_root)
    _ensure_private(run_dir)

    params = load_params(args.instrument)
    prov_cli = {k: (str(v) if isinstance(v, Path) else v) for k, v in vars(args).items()}

    # --- load ---
    y = sr = None
    audio_duration = 0.0
    audio_sha = ""

    def _load() -> None:
        nonlocal y, sr, audio_duration, audio_sha
        if args.events_json:
            audio_sha = hashlib.sha256(Path(args.events_json).read_bytes()).hexdigest()
            if Path(args.stem).exists():
                y, sr = audio.load(Path(args.stem), allow_silence=True)
                audio_duration = len(y) / sr
            else:
                # no stem to grid: synthesise silence covering the events
                import numpy as np

                sr = 22050
                last_t = max((e.offset for e in _load_events_json(args.events_json)), default=1.0)
                y = np.zeros(int(last_t * sr) + sr, dtype=np.float32)
                audio_duration = len(y) / sr
            return
        y, sr = audio.load(Path(args.stem))
        audio_duration = len(y) / sr
        audio_sha = hashlib.sha256(Path(args.stem).read_bytes()).hexdigest()

    # --- resume state (D-013; T-051 auto-resume, D-024 item 18 hashes) ---
    from . import state as state_mod

    if args.events_json:
        audio_sha = hashlib.sha256(Path(args.events_json).read_bytes()).hexdigest()
    elif Path(args.stem).exists():
        audio_sha = hashlib.sha256(Path(args.stem).read_bytes()).hexdigest()
    else:
        audio_sha = ""
    inst_params = params.__dict__ if hasattr(params, "__dict__") else dict(params)
    p_sha = state_mod.params_sha256(args, inst_params)
    prior = state_mod.load(run_dir / "state.json") or state_mod.load(work_root / "state.json")
    skipped: set[str] = set()
    if args.resume_from == "transcribe":
        # forced re-run from transcribe; mismatching audio hash is an error
        if prior and prior.get("audio_sha256") not in (None, "", audio_sha):
            raise InputError("--resume-from transcribe: audio hash mismatch with existing state")
        skipped = {"load"}
    elif prior:
        if prior.get("audio_sha256") not in (None, "", audio_sha):
            print("a2rs: warning: audio hash changed, re-running all stages")
        elif prior.get("params_sha256") not in (None, "", p_sha):
            print("a2rs: warning: params changed, re-running all stages")
        else:
            skipped = set(prior.get("stages_done") or [])

    cur_state = state_mod.new(audio_sha, p_sha)
    cur_state["stages_done"] = [s for s in ((prior or {}).get("stages_done") or [])
                                if s in skipped]

    def _write_state(stage_name: str) -> None:
        if stage_name not in cur_state["stages_done"]:
            cur_state["stages_done"].append(stage_name)
        cur_state["stage"] = stage_name
        cur_state["utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        state_mod.write(run_dir / "state.json", cur_state)
        if run_dir != work_root:
            state_mod.write(work_root / "state.json", cur_state)

    def stage(name: str, fn: Callable[[], object]) -> object:
        # Stages without a replay cache are recomputed even when marked done:
        # they are cheap and deterministic; only `transcribe` (TF inference)
        # replays from its `events_raw.json` cache.
        if name in skipped:
            replay = _REPLAY.get(name)
            if replay is not None:
                return replay()
        hook(f"{name}:start")
        t0 = time.perf_counter()
        out = fn()
        stage_times.append({"name": name, "seconds": round(time.perf_counter() - t0, 6)})
        _write_state(name)
        hook(f"{name}:done")
        return out

    def _replay_transcribe() -> list[NoteEvent]:
        cache = run_dir / "events_raw.json"
        if cache.exists():
            doc = json.loads(cache.read_text())
            return [NoteEvent(onset=float(e["onset"]), offset=float(e["offset"]),
                              midi=int(e["midi"]), velocity=float(e["velocity"]),
                              bend_cents=tuple(e.get("bend_cents") or ()))
                    for e in doc["events"]]
        return _transcribe()  # cache lost: recompute

    _REPLAY: dict[str, Callable[[], object]] = {"transcribe": _replay_transcribe}

    stage("load", _load)
    mode: Literal["wwise", "wem"] = "wem" if args.audio_wem else "wwise"

    # --- transcribe ---
    def _transcribe() -> list[NoteEvent]:
        if args.events_json:
            return _load_events_json(args.events_json)
        return transcribe_run(y, sr)

    def transcribe_run(audio_arr, sample_rate) -> list[NoteEvent]:
        from .transcribe import run as _t

        tuning0 = clean._resolve_tuning(args.instrument, args.tuning)
        return _t(audio_arr, sample_rate, args.instrument, tuning0, args.max_fret,
                  args.capo, params, run_dir)

    raw_events: list[NoteEvent] = stage("transcribe", _transcribe)  # type: ignore[assignment]
    # cache for resume (D-002 layout `events_raw.json`; times = original audio)
    io_atomic_write(
        run_dir / "events_raw.json",
        (json.dumps({"schema_version": 1, "events": [
            {"onset": e.onset, "offset": e.offset, "midi": e.midi,
             "velocity": e.velocity, "bend_cents": list(e.bend_cents)}
            for e in raw_events]}, indent=2, sort_keys=True) + "\n").encode("utf-8"),
    )

    # --- clean ---
    clean_result = stage(
        "clean",
        lambda: clean.run(raw_events, args.instrument, args.tuning, args.max_fret,
                          args.capo, args.auto_tuning, params, strict=args.strict),
    )

    # --- beats ---
    grid: BeatGrid = stage(
        "beats",
        lambda: beats.grid(y, sr, args.bpm, args.first_beat, args.time_signature),
    )

    # --- lead_in ---
    lead_in: LeadIn = stage(
        "lead_in",
        lambda: apply_lead_in(grid, clean_result.events, mode,
                              args.audio_offset, args.drop_early_notes),
    )

    if mode == "wem":
        wem_duration = args.audio_length if args.audio_length is not None else _wem_duration(args.audio_wem)  # type: ignore[arg-type]
        if args.audio_length is not None and abs(wem_duration - args.audio_length) > 0.5:
            raise InputError(
                f"--audio-length {args.audio_length} disagrees with WEM header {wem_duration:.3f}")
        song_length = wem_duration
    else:
        song_length = audio_duration + lead_in.pad_s + lead_in.offset_s

    grid = _clip_extend_grid(lead_in.grid, song_length)

    # --- fretmap ---
    def _fretmap() -> fretmap.FretResult:
        groups = chords.group(lead_in.events, max_notes=len(clean_result.tuning))
        return fretmap.solve(groups, clean_result.tuning, args.max_fret, args.capo)

    fret_result: FretResult = stage("fretmap", _fretmap)

    fretted_notes = [fn for g in fret_result.groups for fn in g]
    if not fretted_notes:
        raise NoNotesError("no notes after lead-in drops and fret mapping")

    # combined dropped fraction over the post-min-duration count (D-023 item 15)
    denom = len(clean_result.events) + clean_result.dropped
    combined_dropped = clean_result.dropped + lead_in.dropped_early + fret_result.dropped
    combined_fraction = (combined_dropped / denom) if denom else 0.0

    # --- quality proxies (D-013) ---
    warnings: list[str] = list(clean_result.warnings) + list(fret_result.warnings)
    onsets = [fn.event.onset for fn in fretted_notes]
    offsets = [fn.event.offset for fn in fretted_notes]
    density_span = max(offsets) - min(onsets)
    note_density = len(fretted_notes) / density_span if density_span > 0 else 0.0
    low_vel = sum(1 for fn in fretted_notes if fn.event.velocity < 0.2) / len(fretted_notes)
    density_limit = 8 if args.instrument == "bass" else 12
    if note_density > 25:
        if not args.force:
            raise QualityError(f"note density {note_density:.1f}/s exceeds 25")
        warnings.append(f"note density {note_density:.1f}/s exceeds 25 (forced)")
    elif note_density > density_limit:
        warnings.append(f"note density {note_density:.1f}/s exceeds {density_limit}")
    if low_vel > 0.3:
        warnings.append(f"{low_vel:.0%} of notes have velocity < 0.2")
    pct = combined_dropped * 100
    if pct > 10 * denom or (args.strict and pct > denom):
        raise RangeError(
            f"{combined_dropped}/{denom} notes dropped ({combined_fraction:.1%}) exceeds "
            f"{'1 % with --strict' if args.strict else '10 %'}")
    if pct > 5 * denom:
        warnings.append(f"{combined_dropped}/{denom} notes dropped ({combined_fraction:.1%})")

    # --- arrangement ---
    def _arrangement():
        artist = args.artist or "Unknown"
        title = args.title or Path(args.stem).stem
        year = args.year if args.year is not None else time.gmtime().tm_year
        key = meta.dlc_key(artist, title, audio_sha, override=args.dlc_key)
        m = Meta(artist=artist, title=title, album=args.album or "a2rs", year=year,
                 dlc_key=key, art=args.art, preview_start=args.preview_start or 0.0,
                 arrangement_name="Bass" if args.instrument == "bass" else "Lead")
        return arrangement.build(fret_result.groups, grid, clean_result.tuning,
                                 args.capo, m, song_length, max_fret=args.max_fret)

    xml = stage("arrangement", _arrangement)

    # --- validate ---
    def _validate() -> None:
        artist = args.artist or "Unknown"
        title = args.title or Path(args.stem).stem
        key = meta.dlc_key(artist, title, audio_sha, override=args.dlc_key)
        import lxml.etree as _et

        root = _et.fromstring(_et.tostring(xml))
        issues = validate.check(root, max_fret=args.max_fret, capo=args.capo, dlc_key=key)
        errors = [i for i in issues if i.severity == "error"]
        if errors:
            detail = "; ".join(f"{i.code}: {i.message}" for i in errors[:5])
            raise ValidationError(f"arrangement validation failed: {detail}")

    stage("validate", _validate)

    xml_path = run_dir / "arrangement.xml"
    from lxml import etree as _et2

    xml_path.write_bytes(_et2.tostring(xml, xml_declaration=True, encoding="utf-8"))

    report: dict[str, object] | None = None
    if args.review:
        shift = lead_in.pad_s + lead_in.offset_s

        def unshift(t: float) -> float:
            return round(t - shift, 6)

        notes_doc = {
            "schema_version": 1,
            "provenance": provenance_collect({**prov_cli, "params_path": params_path()}),
            "instrument": args.instrument,
            "tuning": list(clean_result.tuning),
            "capo": args.capo,
            "events": [
                {"onset": unshift(e.onset), "offset": unshift(e.offset), "midi": e.midi,
                 "velocity": e.velocity, "bend_cents": list(e.bend_cents)}
                for e in lead_in.events
            ],
            "fretted": [
                {"onset": unshift(fn.event.onset), "offset": unshift(fn.event.offset),
                 "midi": fn.event.midi, "velocity": fn.event.velocity,
                 "string": fn.string, "fret": fn.fret}
                for fn in fretted_notes
            ],
        }
        (run_dir / "notes.json").write_text(json.dumps(notes_doc, indent=2, sort_keys=True) + "\n")

        histogram: dict[str, int] = {}
        for g in fret_result.groups:
            histogram[str(len(g))] = histogram.get(str(len(g)), 0) + 1
        ibi = _ibi(grid.beats)
        report = {
            "schema_version": 1,
            "provenance": notes_doc["provenance"],
            "lead_in": {
                "pad_s": float(lead_in.pad_s),
                "offset_s": float(lead_in.offset_s),
                "dropped_early": lead_in.dropped_early,
                "first_downbeat_s": grid.beats[grid.downbeats[0]] if grid.downbeats else 0.0,
            },
            "grid": {"beats": len(grid.beats), "bpm_median": round(60.0 / ibi, 3) if ibi > 0 else 0.0,
                     "unsteady": bool(grid.unsteady)},
            "counts": {
                "events": len(lead_in.events),
                "dropped": combined_dropped,
                "dropped_fraction": combined_fraction,
                "chords": sum(1 for g in fret_result.groups if len(g) >= 2),
                "group_size_histogram": histogram,
            },
            "quality": {
                "note_density": round(note_density, 6),
                "low_velocity_fraction": round(low_vel, 6),
                "dropped_fraction": combined_fraction,
            },
            "warnings": warnings,
            "stages": stage_times,
        }
        (run_dir / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
        _write_notes_mid(run_dir / "notes.mid", sorted(fretted_notes, key=lambda f: f.event.onset),
                         grid, 33 if args.instrument == "bass" else 25)
        _write_pianoroll(run_dir / "pianoroll.png", fretted_notes, song_length)

    # The frozen evidence tests disagree on the layout: T-023 reads
    # `work/<slug>/notes.json` while T-071/T-072b read `work/notes.json`
    # (see DEVIATIONS.md DEV-029). Keep the canonical run layout and mirror
    # review artefacts into the --work root.
    if run_dir != work_root:
        import shutil

        for name in ("events_raw.json", "notes.json", "report.json", "notes.mid",
                     "pianoroll.png", "arrangement.xml"):
            src = run_dir / name
            if src.exists():
                shutil.copy2(src, work_root / name)

    if args.review:
        from .package.ids import load_or_draw

        review_key = meta.dlc_key(args.artist or "Unknown", args.title or Path(args.stem).stem,
                                  audio_sha, override=args.dlc_key)
        load_or_draw(work_root, review_key, new_ids=args.new_ids)
        return Path(slug) / "arrangement.xml"

    # --- WEM: pad/convert audio, or use the caller's pre-rendered WEMs ---
    import shutil

    from . import wwise
    from .package import volume as volume_mod

    def _wem() -> tuple[Path, Path, float, float]:
        if args.audio_wem:
            main_wem = run_dir / "audio.wem"
            shutil.copyfile(args.audio_wem, main_wem)
            if args.audio_wem_preview:
                preview_wem = run_dir / "audio_preview.wem"
                shutil.copyfile(args.audio_wem_preview, preview_wem)
                vol_preview = volume_mod.compute(args.stem)
            else:
                preview_wem = main_wem
                warnings.append("no preview WEM supplied; reusing main WEM")
            vol_main = volume_mod.compute(args.stem)
            return main_wem, preview_wem, vol_main, vol_preview if args.audio_wem_preview else vol_main

        import numpy as np
        import soundfile as sf

        padded = run_dir / "audio_padded.wav"
        pad_frames = int(round(lead_in.pad_s * sr))
        sf.write(str(padded), np.concatenate((np.zeros(pad_frames, dtype=np.float32), y)), sr)
        main_wem = run_dir / "audio.wem"
        wwise.convert(padded, main_wem, timeout_s=args.wwise_timeout)
        preview_start = args.preview_start if args.preview_start is not None else song_length * 0.25
        preview_wav = run_dir / "audio_preview.wav"
        wwise.preview_excerpt(padded, preview_start, preview_wav)
        preview_wem = run_dir / "audio_preview.wem"
        wwise.convert(preview_wav, preview_wem, timeout_s=args.wwise_timeout)
        return main_wem, preview_wem, volume_mod.compute(padded), volume_mod.compute(preview_wav)

    main_wem, preview_wem, vol_main, vol_preview = stage("wem", _wem)  # type: ignore[misc]

    # --- package ---
    artist = args.artist or "Unknown"
    title = args.title or Path(args.stem).stem
    key = meta.dlc_key(artist, title, audio_sha, override=args.dlc_key)

    def _package() -> Path:
        from .package import build as package_build
        from .package.ids import load_or_draw
        from .types import ArrangementInput, Project

        bank_ids, persistent_id, master_id = load_or_draw(work_root, key, new_ids=args.new_ids)
        tone = run_dir / "tone.json"
        arrangement.write_tone(tone, arrangement.default_tone(args.instrument, key))
        package_meta = Meta(
            artist=artist, title=title, album=args.album or "a2rs",
            year=args.year if args.year is not None else time.gmtime().tm_year,
            dlc_key=key, art=args.art,
            preview_start=args.preview_start if args.preview_start is not None else song_length * 0.25,
            arrangement_name="Bass" if args.instrument == "bass" else "Lead",
        )
        project = Project(
            meta=package_meta,
            arrangements=[ArrangementInput(
                xml=xml_path, tone=tone, persistent_id=persistent_id, master_id=master_id,
                route_mask=4 if args.instrument == "bass" else 1,
            )],
            wem_main=main_wem, wem_preview=preview_wem,
            volume_main=vol_main, volume_preview=vol_preview,
        )
        out_root = Path(args.out)
        out_root.mkdir(parents=True, exist_ok=True)
        staging = out_root / f".{key.lower()}-package.tmp"
        shutil.rmtree(staging, ignore_errors=True)
        try:
            staged_psarc = package_build.build(project, staging, ids=bank_ids)
            final_psarc = out_root / staged_psarc.name
            io_atomic_write(final_psarc, staged_psarc.read_bytes())
        except A2RSError:
            raise
        except Exception as exc:
            raise PackageError(f"package build failed: {exc}") from exc
        finally:
            shutil.rmtree(staging, ignore_errors=True)
        return final_psarc

    psarc: Path = stage("package", _package)  # type: ignore[assignment]

    if report is None:
        report = {
            "schema_version": 1,
            "provenance": provenance_collect({**prov_cli, "params_path": params_path()}),
            "warnings": warnings,
            "stages": stage_times,
        }

    def _write_final_report(verify_ok: bool, checks: list[dict[str, object]] | None = None) -> None:
        assert report is not None
        report["package"] = {
            "path": str(psarc), "verify_ok": verify_ok,
            "checks": checks or [],
        }
        report["warnings"] = warnings
        report["stages"] = stage_times
        payload = (json.dumps(report, indent=2, sort_keys=True) + "\n").encode("utf-8")
        io_atomic_write(run_dir / "report.json", payload)
        if run_dir != work_root:
            io_atomic_write(work_root / "report.json", payload)

    # --- verify: a failed check or injected fault keeps the package ---
    from .verify import run as verify_run

    try:
        verification = stage("verify", lambda: verify_run(psarc, xml_path))
        if not verification.ok:
            failed = [c.id for c in verification.checks if not c.passed]
            raise VerifyError("package verification failed: " + ", ".join(failed))
    except Exception:
        _write_final_report(False)
        raise

    checks = [{"id": c.id, "passed": c.passed, "detail": c.detail}
              for c in verification.checks]
    _write_final_report(True, checks)
    return psarc


def params_path() -> str:
    from .params import path as _params_path

    return _params_path()
