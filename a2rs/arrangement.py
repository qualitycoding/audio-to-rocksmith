"""a2rs.arrangement — arrangement XML construction and parsing (D-009, D-009a, D-028).

Builds one <song> element per D-009 (flat DD: a single level, difficulty 0,
holding every note), parses arrangement XML back to chart time (D-028 item 13:
``ParsedXml.grid.lead_in == 0.0``), and supplies the default tones copied
verbatim from the Rocksmith2014.NET integration project (D-009a).
"""

from __future__ import annotations

import json
import math
from datetime import datetime, timezone
from pathlib import Path
import xml.etree.ElementTree as ET  # stdlib, used for parsing only

from lxml import etree

from .types import BeatGrid, FretNote, Meta, NoteEvent, ParsedXml, Tuning

_GUITAR_STD: Tuning = (40, 45, 50, 55, 59, 64)
_BASS_STD: Tuning = (28, 33, 38, 43)
_RES = Path(__file__).resolve().parent / "_vendor" / "res"

_HOP_S = 256.0 / 22050.0  # basic-pitch frame hop (D-005)


class ArrangementSong(etree.ElementBase):
    """<song> element returned by build().

    The serialized XML is exactly the D-009 document (XSD-valid; chordTemplate
    identity is positional, as in Rocksmith).  This class only adds read-only
    convenience lookups used by callers: ``songLength`` reads the child element,
    and a chordTemplate's ``chordId`` is its position among its siblings.
    """

    def get(self, key: str, default: object = None) -> object:
        if key == "songLength" and self.tag == "song":
            value = self.findtext("songLength")
            if value is not None:
                return value
        if key == "chordId" and self.tag == "chordTemplate":
            parent = self.getparent()
            if parent is not None:
                siblings = [c for c in parent if c.tag == "chordTemplate"]
                return str(siblings.index(self))
        return super().get(key, default)  # type: ignore[no-any-return]


_CLASS_PARSER = etree.XMLParser()
_CLASS_PARSER.set_element_class_lookup(etree.ElementDefaultClassLookup(element=ArrangementSong))


def _std_tuning(arrangement_name: str) -> Tuning:
    return _BASS_STD if arrangement_name.strip().lower() == "bass" else _GUITAR_STD


def _t(x: float) -> str:
    """Time string truncated to 3 decimals, like Rocksmith2014.XML TimeCodeFromFloatString."""
    if x == 0:
        return "0"
    neg = x < 0
    s = f"{abs(x):.6f}"
    i, d = s.split(".")
    d3 = d[:3].rstrip("0")
    out = i + ("." + d3 if d3 else "")
    return ("-" if neg else "") + out


def _ibi(beats: tuple[float, ...]) -> float:
    if len(beats) < 2:
        return 0.5
    deltas = [b - a for a, b in zip(beats, beats[1:])]
    deltas.sort()
    return deltas[len(deltas) // 2]


def _el(parent: etree._Element, tag: str, text: str | None = None, **attrs: str) -> etree._Element:
    e = etree.SubElement(parent, tag, attrs)
    if text is not None:
        e.text = text
    return e


def _template_key(group: list[FretNote], n_strings: int) -> tuple[int, ...]:
    frets = [-1] * 6
    for fn in group:
        if 0 <= fn.string < 6:
            frets[fn.string] = fn.fret
    return tuple(frets)


def _bend(ev: NoteEvent) -> tuple[list[tuple[float, float]], int] | None:
    """D-009 bends: |bend| >= 50 cents sustained >= 60 ms -> bendValues."""
    bc = ev.bend_cents
    if not bc or len(bc) * _HOP_S < 0.060 or max(abs(c) for c in bc) < 50.0:
        return None
    steps: list[tuple[float, float]] = []
    prev = 0.0
    for i, c in enumerate(bc):
        s = round(c / 100.0 * 2.0) / 2.0  # semitone steps of 0.5
        if i == 0 or s != prev:
            steps.append((i * _HOP_S, s))
            prev = s
    if steps and steps[-1][1] != 0.0:
        steps.append((len(bc) * _HOP_S, 0.0))
    return steps, math.ceil(max(s for _, s in steps))


def _note_element(parent: etree._Element, fn: FretNote, sustain: float, max_fret: int, tag: str = "note") -> None:
    attrs = {"time": _t(fn.event.onset), "string": str(fn.string), "fret": str(fn.fret)}
    if fn.event.offset > fn.event.onset:
        attrs["sustain"] = _t(sustain)
    if fn.fret > max_fret:
        attrs["ignore"] = "1"
    bd = _bend(fn.event)
    if bd is None:
        _el(parent, tag, **attrs)
        return
    steps, bend_attr = bd
    attrs["bend"] = str(bend_attr)
    note = _el(parent, tag, **attrs)
    bvs = _el(note, "bendValues", count=str(len(steps)))
    for t, s in steps:
        _el(bvs, "bendValue", time=_t(t), step=str(s))


def build(
    fretted: list[list[FretNote]],
    grid: BeatGrid,
    tuning: Tuning,
    capo: int,
    meta: Meta,
    song_length: float,
    max_fret: int = 22,
    tone_key: str = "Tone_A",
) -> etree._Element:
    """D-009; writes one <tones> entry tone_key and tonebase = tone_key (D-023 item 16)."""
    beats = list(grid.beats)
    ibi = _ibi(grid.beats)
    downbeats = [beats[i] for i in grid.downbeats]
    ts_num = grid.ts[0] if grid.ts else 4

    events = sorted((fn for g in fretted for fn in g), key=lambda f: f.event.onset)
    groups = sorted(fretted, key=lambda g: g[0].event.onset)
    last_note_end = max((fn.event.offset for fn in events), default=0.0)
    first_onset = min((fn.event.onset for fn in events), default=beats[0] if beats else 0.0)

    # --- phrases (layout fixed in R-109) ---
    end_time = min(last_note_end + ibi, beats[-1] - 0.001 if beats else song_length - 0.001)
    end_time = min(end_time, song_length - 0.001)
    if end_time < 0:
        end_time = 0.0
    first_db = max((d for d in downbeats if d <= first_onset + 1e-9), default=downbeats[0] if downbeats else beats[0])
    n_bars = max(1, sum(1 for d in downbeats if first_db <= d < end_time))
    iter_bars = max(math.ceil(n_bars / 90), min(8, n_bars // 4), 1)
    db_from_first = [d for d in downbeats if d >= first_db - 1e-9]
    default_times = db_from_first[::iter_bars]
    default_times = [d for d in default_times if d < end_time - 1e-9]
    if not default_times or default_times[0] > first_db + 1e-9:
        default_times.insert(0, first_db)

    song = etree.Element("song", version=meta.version)
    _el(song, "title", meta.title)
    _el(song, "arrangement", meta.arrangement_name)
    _el(song, "part", "1")
    _el(song, "offset", _t(-grid.lead_in))
    _el(song, "centOffset", "0")
    _el(song, "songLength", _t(song_length))
    _el(song, "startBeat", _t(beats[0] if beats else 0.0))
    _el(song, "averageTempo", _t(round(60.0 / ibi, 3)) if ibi > 0 else "0")
    std = _std_tuning(meta.arrangement_name)
    tel = _el(song, "tuning")
    for i in range(6):
        off = tuning[i] - std[i] if i < len(tuning) else 0
        tel.set(f"string{i}", str(off))
    _el(song, "capo", str(capo))
    _el(song, "artistName", meta.artist)
    _el(song, "artistNameSort", meta.artist_sort or meta.artist)
    _el(song, "albumName", meta.album)
    _el(song, "albumNameSort", meta.album_sort or meta.album)
    _el(song, "albumYear", str(meta.year))
    _el(song, "crowdSpeed", "1")

    is_bass = meta.arrangement_name.strip().lower() == "bass"
    has_open = any(fn.fret == 0 for fn in events)
    has_bend = any(_bend(fn.event) is not None for fn in events)
    props = {
        "represent": "1", "bonusArr": "0",
        "standardTuning": "1" if tuple(tuning[: len(std)]) == std else "0",
        "openChords": "1" if has_open else "0",
        "doubleStops": "1" if any(len(g) == 2 for g in groups) else "0",
        "bends": "1" if has_bend else "0",
        "bassPick": "0", "pathLead": "0" if is_bass else "1",
        "pathRhythm": "0", "pathBass": "1" if is_bass else "0",
    }
    _el(song, "arrangementProperties", **props)
    stamp = datetime.now(timezone.utc).strftime("%-m-%-d-%y %H:%M")
    _el(song, "lastConversionDateTime", stamp)
    _el(song, "songNameSort", meta.title_sort or meta.title)

    # --- phrases / phraseIterations ---
    phrases = _el(song, "phrases", count="3")
    _el(phrases, "phrase", maxDifficulty="0", name="COUNT")
    _el(phrases, "phrase", maxDifficulty="9", name="default")
    _el(phrases, "phrase", maxDifficulty="0", name="END")
    iters = _el(song, "phraseIterations", count=str(2 + len(default_times)))
    _el(iters, "phraseIteration", time=_t(beats[0] if beats else 0.0), phraseId="0")
    for d in default_times:
        _el(iters, "phraseIteration", time=_t(d), phraseId="1")
    _el(iters, "phraseIteration", time=_t(end_time), phraseId="2")

    # --- chord templates ---
    templates: list[tuple[int, ...]] = []
    tpl_ids: dict[tuple[int, ...], int] = {}
    chord_groups = [g for g in groups if len(g) >= 2]
    for g in chord_groups:
        key = _template_key(g, len(tuning))
        if key not in tpl_ids:
            tpl_ids[key] = len(templates)
            templates.append(key)
    ct = _el(song, "chordTemplates", count=str(len(templates)))
    for key in templates:
        attrs = {"chordName": "", "displayName": ""}
        for i, f in enumerate(key):
            if f >= 0:
                attrs[f"fret{i}"] = str(f)
        _el(ct, "chordTemplate", **attrs)

    # --- ebeats ---
    eb = _el(song, "ebeats", count=str(len(beats)))
    measure = 0
    dbset = set(grid.downbeats)
    for i, b in enumerate(beats):
        if i in dbset:
            measure += 1
            _el(eb, "ebeat", time=_t(b), measure=str(measure))
        else:
            _el(eb, "ebeat", time=_t(b))

    # --- sections: one per 16-bar block from the first note bar ---
    secs = _el(song, "sections", count="0")
    bar_starts = [d for d in downbeats]
    if bar_starts:
        start_bar = max((i for i, d in enumerate(bar_starts) if d <= first_onset + 1e-9), default=0)
        end_bar = min((i for i, d in enumerate(bar_starts) if d < end_time - 1e-9), default=len(bar_starts) - 1)
        sections: list[tuple[str, float]] = []
        i = start_bar
        while i <= end_bar:
            j = min(i + 16, end_bar + 1)
            block_end = bar_starts[j] if j < len(bar_starts) else end_time + ibi * ts_num
            has_note = any(
                bar_starts[i] - 1e-9 <= fn.event.onset < block_end - 1e-9 for fn in events
            )
            sections.append(("riff" if has_note else "noguitar", bar_starts[i]))
            i = j
        secs.set("count", str(len(sections)))
        for k, (name, t0) in enumerate(sections):
            _el(secs, "section", name=name, number=str(k + 1), startTime=_t(t0))

    _el(song, "events", count="0")

    # --- level ---
    level = _el(song, "levels", count="1")
    lv = _el(level, "level", difficulty="0")
    notes_el = _el(lv, "notes", count="0")
    chords_el = _el(lv, "chords", count="0")
    anchors_el = _el(lv, "anchors", count="0")
    hs_el = _el(lv, "handShapes", count="0")

    singletons = [g[0] for g in groups if len(g) == 1]
    notes_el.set("count", str(len(singletons)))
    for fn in singletons:
        _note_element(notes_el, fn, fn.event.offset - fn.event.onset, max_fret)

    chords_el.set("count", str(len(chord_groups)))
    chord_times = [g[0].event.onset for g in chord_groups]
    for g in chord_groups:
        sustain = max(fn.event.offset for fn in g) - g[0].event.onset
        chord = _el(chords_el, "chord", time=_t(g[0].event.onset), chordId=str(tpl_ids[_template_key(g, len(tuning))]))
        for fn in g:
            _note_element(chord, fn, sustain, max_fret, tag="chordNote")

    # --- anchors (D-009; copy rule as EOFFixes.fixPhraseStartAnchors) ---
    anchors: list[tuple[float, int, int]] = [(0.0, 1, 4)]
    default_starts = set(default_times)

    next_iter = list(default_times) + [end_time]
    for g in groups:
        frets = [fn.fret for fn in g if fn.fret >= 1]
        if not frets:
            continue
        _, af, aw = anchors[-1]
        if all(af <= f <= af + aw - 1 for f in frets):
            continue
        t0 = g[0].event.onset
        horizon = next((d for d in next_iter if d > t0 + 1e-9), end_time + ibi * ts_num)
        near = [fn.fret for fn in events if t0 - 1e-9 <= fn.event.onset < t0 + ibi and fn.fret >= 1]
        far = [fn.fret for fn in events if t0 - 1e-9 <= fn.event.onset < horizon - 1e-9 and fn.fret >= 1]
        fret = min(near) if near else min(frets)
        span = (max(far) - min(far)) if far else 0
        anchors.append((t0, fret, max(4, span + 1)))

    # one anchor per default-phrase iteration start (copy active when no fretted note)
    existing = {a[0] for a in anchors}
    for s in sorted(default_starts):
        if any(abs(s - a[0]) < 1e-9 for a in anchors):
            continue
        _, af, aw = anchors[-1]
        anchors.append((s, af, aw))
    anchors.sort(key=lambda a: a[0])
    anchors_el.set("count", str(len(anchors)))
    for t0, fret, width in anchors:
        _el(anchors_el, "anchor", time=_t(t0), fret=str(fret), width=str(width))

    # --- handShapes: chord duration (min 1 beat, clamped to the next chord) ---
    hs_el.set("count", str(len(chord_groups)))
    for k, g in enumerate(chord_groups):
        t0 = g[0].event.onset
        dur = max(max(fn.event.offset for fn in g) - t0, ibi)
        end = t0 + dur
        if k + 1 < len(chord_times):
            end = min(end, chord_times[k + 1])
        _el(hs_el, "handShape", chordId=str(tpl_ids[_template_key(g, len(tuning))]),
            startTime=_t(t0), endTime=_t(end))

    # --- tones (D-023 item 16) ---
    _el(song, "tonebase", tone_key)
    tones = _el(song, "tones", count="1")
    _el(tones, "tone", time="0", name=tone_key)
    return etree.fromstring(etree.tostring(song), _CLASS_PARSER)


def parse_arrangement(xml: Path) -> ParsedXml:
    """D-028 item 13: chart time, grid.lead_in = 0.0."""
    # defusedxml: user-edited XML is an untrusted input seam (T-053b); DTDs and
    # entities are rejected before any expansion.
    from defusedxml import ElementTree as DefusedET

    root = DefusedET.parse(Path(xml)).getroot()
    beats = tuple(float(e.get("time")) for e in root.findall("ebeats/ebeat"))
    downbeats = tuple(
        i for i, e in enumerate(root.findall("ebeats/ebeat")) if e.get("measure") is not None
    )
    ts_attr = root.findtext("timeSignature") or "4/4"
    try:
        ts = (int(ts_attr.split("/")[0]), int(ts_attr.split("/")[1]))
    except (ValueError, IndexError):
        ts = (4, 4)
    grid = BeatGrid(beats=beats, downbeats=downbeats, ts=ts, unsteady=False, lead_in=0.0)
    song_length = float(root.findtext("songLength") or 0.0)
    capo = int(root.findtext("capo") or 0)
    std = _std_tuning(root.findtext("arrangement") or "Lead")
    tuning: list[int] = []
    tel = root.find("tuning")
    for i in range(6):
        off = int(tel.get(f"string{i}")) if tel is not None and tel.get(f"string{i}") else 0
        base = std[i] if i < len(std) else (std[-1] if std else 40) + (i - len(std) + 1) * 5
        tuning.append(base + off)
    tuning_t: Tuning = tuple(tuning)

    def _pitch(string: int, fret: int) -> int:
        open_midi = tuning_t[string] if string < len(tuning_t) else std[0]
        if capo > 0 and fret == 0:
            return open_midi + capo
        return open_midi + fret

    groups: list[list[FretNote]] = []
    for level in root.findall("levels/level"):
        for note in level.findall("notes/note"):
            t = float(note.get("time"))
            sus = float(note.get("sustain") or 0.0)
            ev = NoteEvent(onset=t, offset=t + max(sus, 1e-3), midi=_pitch(int(note.get("string")), int(note.get("fret"))),
                           velocity=0.6)
            groups.append([FretNote(ev, int(note.get("string")), int(note.get("fret")))])
        for chord in level.findall("chords/chord"):
            members = []
            t = float(chord.get("time"))
            for cn in chord.findall("chordNote"):
                sus = float(cn.get("sustain") or 0.0)
                ev = NoteEvent(onset=t, offset=t + max(sus, 1e-3), midi=_pitch(int(cn.get("string")), int(cn.get("fret"))),
                               velocity=0.6)
                members.append(FretNote(ev, int(cn.get("string")), int(cn.get("fret"))))
            if members:
                groups.append(members)
    groups.sort(key=lambda g: g[0].event.onset)
    return ParsedXml(groups=groups, grid=grid, song_length=song_length, tuning=tuning_t, capo=capo)


def parse_fretnotes(xml: Path) -> list[FretNote]:
    """flattened parse_arrangement(xml).groups (D-026 item 3)."""
    return [fn for group in parse_arrangement(xml).groups for fn in group]


def default_tone(instrument: str, dlc_key: str) -> dict:
    """D-026 item 14; Key = <dlc_key lower>_<guitar|bass>."""
    name = "bass" if instrument.strip().lower() == "bass" else "guitar"
    data = json.loads((_RES / f"default_tone_{name}.json").read_text(encoding="utf-8"))
    tone = dict(data)
    tone["Key"] = f"{dlc_key.lower()}_{name}"
    return tone


def write_tone(path: Path, tone: dict) -> None:
    """D-026 item 14."""
    Path(path).write_text(json.dumps(tone, indent=2, sort_keys=True) + "\n", encoding="utf-8")
