"""a2rs.package.showlights — showlights XML generator (S-022, D-010).

Python port of Rocksmith2014.NET ``ShowLightGenerator``.  Fog notes are drawn
with a seeded RNG (``seed``); beam notes follow the note-derived MIDI mapping
and the 0.35 s minimum gap; laser notes switch on at the first solo section
(or 60% of the song) and off five seconds before the end.
"""

from __future__ import annotations

import random
import xml.etree.ElementTree as ET
from pathlib import Path

from a2rs.sng import from_xml

FOG_MIN = 24
FOG_MAX = 35
BEAM_OFF = 42
BEAM_MIN = 48
BEAM_MAX = 59
LASERS_OFF = 66
LASERS_ON = 67

_STANDARD_MIDI = [40, 45, 50, 55, 59, 64]


def _is_beam(note: int) -> bool:
    return BEAM_MIN <= note <= BEAM_MAX or note == BEAM_OFF


def _is_fog(note: int) -> bool:
    return FOG_MIN <= note <= FOG_MAX


def _to_midi_note(song, note) -> int:
    if note.chordId == 0xFFFFFFFF:
        fret = note.fret
        capo = song.metadata.capo
        if capo > 0 and fret == 0:
            fret = capo
        return _STANDARD_MIDI[note.string] + song.metadata.tuning[note.string] + fret
    chord = song.chordTemplates[note.chordId]
    return next((n for n in chord.notes if n > 0), 0)


def _get_midi_notes(song) -> list[tuple[float, int]]:
    out = []
    for pi in song.phraseIterations:
        max_diff = song.phrases[pi.phraseId].maxDifficulty
        for note in song.levels[max_diff].notes:
            if pi.time <= note.time < pi.endTime:
                out.append((float(note.time), _to_midi_note(song, note)))
    return out


def _generate_fog_notes(song, rng: random.Random) -> list[tuple[int, int]]:
    section_notes: dict[str, int] = {}
    out: list[tuple[int, int]] = []
    prev_name = ""
    for sec in song.sections:
        name = sec.name
        if name == prev_name:
            continue
        prev_name = name
        if name not in section_notes:
            prev_note = out[-1][1] if out else 0
            while True:
                note = rng.randint(FOG_MIN, FOG_MAX)
                if note != prev_note:
                    break
            section_notes[name] = note
        out.append((int(sec.startTime * 1000), section_notes[name]))
    return out


def _generate_beam_notes(song) -> list[tuple[int, int]]:
    min_gap = 0.35
    out: list[tuple[float, int]] = []
    for time, midi in _get_midi_notes(song):
        beam = BEAM_MIN + (midi % 12)
        if not out:
            out.append((time, beam))
        else:
            prev_time, prev_note = out[-1]
            if time - prev_time >= min_gap and beam != prev_note:
                out.append((time, beam))
    return [(int(t * 1000), n) for t, n in out]


def _generate_laser_notes(song) -> list[tuple[int, int]]:
    solo = next((s for s in song.sections if s.name.lower().startswith("solo")), None)
    on_time = solo.startTime if solo else song.metadata.songLength * 0.6
    return [
        (int(on_time * 1000), LASERS_ON),
        (int((song.metadata.songLength - 5.0) * 1000), LASERS_OFF),
    ]


def _generate(song, seed: int | None) -> list[tuple[int, int]]:
    rng = random.Random(seed)
    lights = []
    lights += _generate_fog_notes(song, rng)
    lights += _generate_beam_notes(song)
    lights += _generate_laser_notes(song)
    if not any(_is_beam(n) for _, n in lights):
        lights.append((0, BEAM_MIN))
    if not any(_is_fog(n) for _, n in lights):
        lights.append((0, FOG_MIN))
    lights.append((int(song.metadata.songLength * 1000), FOG_MAX))
    lights.sort(key=lambda x: x[0])
    return lights


def create(xml, seed: int | None = None) -> str:
    """Generate the showlights XML for an arrangement XML path/element."""
    root = ET.parse(Path(xml)).getroot() if isinstance(xml, (str, Path)) else xml
    song = from_xml(root)
    lights = _generate(song, seed)
    lines = ['<?xml version="1.0" encoding="utf-8"?>', f'<showlights count="{len(lights)}">']
    for ms, note in lights:
        lines.append(f'  <showlight time="{ms / 1000.0:.3f}" note="{note}" />')
    lines.append('</showlights>')
    return "\n".join(lines) + "\n"
