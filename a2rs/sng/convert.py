"""XML -> SNG conversion — Python port of Rocksmith2014.NET Conversion
(xmlToSng, XmlToSng.fs / XmlToSngNote.fs / XmlToSngLevel.fs / AccuData.fs /
Utils.fs / NoteFlagFunctions.fs / Midi.fs @ b87c9a3; S-021, D-016).

One function per F# function; F# names in docstrings.  Produces plain dicts
matching the vendored ``_Song`` construct schema.
"""

from __future__ import annotations

import struct
from dataclasses import dataclass, field

from .fsharp_hash import hash_note
from . import reader as R

# ---------------------------------------------------------------------------
# SNG enum values (SNG/Types/Masks.fs, Types/DNA.fs)
# ---------------------------------------------------------------------------

class BeatMask:
    NONE = 0
    FIRST_BEAT_OF_MEASURE = 0b01
    EVEN_MEASURE = 0b10


class ChordMask:
    NONE = 0
    ARPEGGIO = 0b01
    NOP = 0b10


class NoteMask:
    NONE = 0
    CHORD = 1 << 1
    OPEN = 1 << 2
    FRET_HAND_MUTE = 1 << 3
    TREMOLO = 1 << 4
    HARMONIC = 1 << 5
    PALM_MUTE = 1 << 6
    SLAP = 1 << 7
    PLUCK = 1 << 8
    HAMMER_ON = 1 << 9
    PULL_OFF = 1 << 10
    SLIDE = 1 << 11
    BEND = 1 << 12
    SUSTAIN = 1 << 13
    TAP = 1 << 14
    PINCH_HARMONIC = 1 << 15
    VIBRATO = 1 << 16
    MUTE = 1 << 17
    IGNORE = 1 << 18
    LEFT_HAND = 1 << 19
    RIGHT_HAND = 1 << 20
    HIGH_DENSITY = 1 << 21
    UNPITCHED_SLIDE = 1 << 22
    SINGLE = 1 << 23
    CHORD_NOTES = 1 << 24
    DOUBLE_STOP = 1 << 25
    ACCENT = 1 << 26
    PARENT = 1 << 27
    CHILD = 1 << 28
    ARPEGGIO = 1 << 29
    CHORD_PANEL = 1 << 31


class DnaId:
    NONE = 0
    SOLO = 1
    RIFF = 2
    CHORD = 3


# Uninitialized values found in anchors that have no notes (XmlToSng.fs)
_UNINIT_FIRST_NOTE = 3.4028234663852886e38
_UNINIT_LAST_NOTE = 1.1754943508222875e-38

STRING_COUNT = 6

# XmlToSngNote.XmlChordNoteMask
_XML_CHORD_NOTE_MASK = (
    (1 << 0) | (1 << 1) | (1 << 8)      # LinkNext | Accent | Tremolo
    | (1 << 5) | (1 << 2) | (1 << 3)    # FretHandMute | HammerOn | Harmonic
    | (1 << 6) | (1 << 9) | (1 << 12)   # PalmMute | PinchHarmonic | Pluck
    | (1 << 7) | (1 << 11)              # PullOff | Slap
)

# XML NoteMask bits (Rocksmith2014.XML/Note.cs)
_XML_NOTE_LINKNEXT = 1 << 0
_XML_NOTE_PICKDIRECTION = 1 << 10

_STANDARD_TUNING_MIDI = [40, 45, 50, 55, 59, 64]


def _f32(x: float) -> float:
    """Round a Python float to float32 precision (F# float32 storage)."""
    return struct.unpack("<f", struct.pack("<f", x))[0]


def ms_to_sec(ms: int) -> float:
    """Utils.msToSec: float32(time) / 1000.0f."""
    return _f32(_f32(float(ms)) / _f32(1000.0))


def _u16(v: int) -> int:
    return v & 0xFFFF


def _u32(v: int) -> int:
    return v & 0xFFFFFFFF


# ---------------------------------------------------------------------------
# Utils.fs ports
# ---------------------------------------------------------------------------

def find_pi_id(inclusive: bool, time: int, iterations: list) -> int:
    """Utils.findPiId."""
    id_ = len(iterations) - 1
    while id_ > 0 and not (
        (inclusive and iterations[id_].time == time) or iterations[id_].time < time
    ):
        id_ -= 1
    return id_


def find_beat_phrase_iteration_id(time: int, iterations: list) -> int:
    return find_pi_id(False, time, iterations)


def find_phrase_iteration_id(time: int, iterations: list) -> int:
    return find_pi_id(True, time, iterations)


def find_section_id(time: int, sections: list) -> int:
    """Utils.findSectionId."""
    id_ = len(sections) - 1
    while id_ > 0 and sections[id_].time > time:
        id_ -= 1
    return id_


def find_anchor(time: int, anchors: list):
    """Utils.findAnchor."""
    for index in range(len(anchors) - 1, -1, -1):
        if anchors[index].time <= time:
            return anchors[index]
    raise ValueError(f"No anchor found for note at time {ms_to_sec(time):.3f}.")


def find_finger_print_id(time: float, fingerprints: list) -> int:
    """Utils.findFingerPrintId."""
    def find(index: int) -> int:
        if index == len(fingerprints) or fingerprints[index]["startTime"] > time:
            return -1
        fp = fingerprints[index]
        if fp["startTime"] <= time < fp["endTime"]:
            return index
        return find(index + 1)

    return find(0)


def _find_index(start_index: int, time: int, note_times: list) -> int:
    for index in range(start_index, len(note_times)):
        if note_times[index] >= time:
            return index
    return -1


def find_first_and_last_time(note_times: list, start_time: int, end_time: int):
    """Utils.findFirstAndLastTime -> (first, last) or None."""
    if not note_times:
        start_index = 0
    else:
        mid = len(note_times) // 2
        start_index = mid if note_times[mid] < start_time else 0
    first_index = _find_index(start_index, start_time, note_times)
    if first_index == -1 or note_times[first_index] >= end_time:
        return None
    i = _find_index(first_index, end_time, note_times)
    last_index = len(note_times) - 1 if i == -1 else i - 1
    return first_index, last_index


# ---------------------------------------------------------------------------
# Midi.fs ports
# ---------------------------------------------------------------------------

def to_midi_note(string: int, fret: int, tuning: list, capo: int, is_bass: bool) -> int:
    """Midi.toMidiNote."""
    if capo > 0 and fret == 0:
        fret = capo
    offset = -12 if is_bass else 0
    return _STANDARD_TUNING_MIDI[string] + tuning[string] + fret + offset


def map_to_midi_notes(meta: R.MetaData, frets: list) -> list:
    """Midi.mapToMidiNotes."""
    strings = meta.tuning.strings
    capo = meta.capo
    is_bass = meta.arrangement_properties.path_bass
    return [
        -1 if frets[s] == -1 else to_midi_note(s, frets[s], strings, capo, is_bass)
        for s in range(6)
    ]


# ---------------------------------------------------------------------------
# NoteFlagFunctions.fs ports (NoteFlagger)
# ---------------------------------------------------------------------------

def flag_always(previous, current: dict) -> int:
    """NoteFlagFunctions.always."""
    return 1 if current["fret"] != 0 else 0


def flag_never(previous, current: dict) -> int:
    """NoteFlagFunctions.never."""
    return 0


def flag_on_anchor_change(previous, current: dict) -> int:
    """NoteFlagFunctions.onAnchorChange."""
    if current["fret"] == 0:
        return 0
    if previous is None:
        return 1
    return 1 if previous["anchorFret"] != current["anchorFret"] else 0


# ---------------------------------------------------------------------------
# AccuData.fs port
# ---------------------------------------------------------------------------

@dataclass
class AccuData:
    """AccuData (chordNotes dedup uses F# ChordNotes custom equality)."""
    string_masks: list = field(default_factory=list)      # [section][36] int8
    chord_notes: list = field(default_factory=list)       # list of ChordNote containers
    chord_notes_map: dict = field(default_factory=dict)   # canonical key -> id
    anchor_extensions: list = field(default_factory=list) # [difficulty] list
    notes_in_pi_excl: list = field(default_factory=list)  # [difficulty][pi]
    notes_in_pi_all: list = field(default_factory=list)   # [difficulty][pi]
    note_counts: dict = field(default_factory=lambda: {"easy": 0, "medium": 0, "hard": 0, "ignored": 0})

    @classmethod
    def init(cls, arr: R.Arrangement) -> "AccuData":
        return cls(
            string_masks=[[0] * 36 for _ in arr.sections],
            anchor_extensions=[[] for _ in arr.levels],
            notes_in_pi_excl=[[0] * len(arr.phrase_iterations) for _ in arr.levels],
            notes_in_pi_all=[[0] * len(arr.phrase_iterations) for _ in arr.levels],
        )

    def add_note(self, pi: int, difficulty: int, hero_levels: R.HeroLevels, ignored: bool) -> None:
        """AccuData.AddNote."""
        self.notes_in_pi_all[difficulty][pi] += 1
        if not ignored:
            self.notes_in_pi_excl[difficulty][pi] += 1
        if hero_levels.easy == difficulty:
            self.note_counts["easy"] += 1
        if hero_levels.medium == difficulty:
            self.note_counts["medium"] += 1
        if hero_levels.hard == difficulty:
            self.note_counts["hard"] += 1
            if ignored:
                self.note_counts["ignored"] += 1


def _bend_key(bend: dict) -> tuple:
    return (bend["time"], bend["step"])


def _chord_notes_key(cn: dict) -> tuple:
    """Canonical key under F# ChordNotes custom equality (incl. BendData32 prefix equality)."""
    masks = tuple(cn["mask"])
    bends = tuple(
        (0,) if b["count"] == 0 else (1, tuple(_bend_key(x) for x in b["bendValues"][: b["count"]]))
        for b in cn["bends"]
    )
    return (
        masks,
        bends,
        tuple(cn["slideTo"]),
        tuple(cn["slideUnpitchTo"]),
        tuple(cn["vibrato"]),
    )


# ---------------------------------------------------------------------------
# XmlEntities.fs ports
# ---------------------------------------------------------------------------

def get_time_code(entity) -> int:
    """XmlEntities.getTimeCode."""
    return entity[1].time


def get_sustain(entity) -> int:
    """XmlEntities.getSustain."""
    ent = entity[1]
    if entity[0] == "note":
        return ent.sustain
    if ent.chord_notes:
        return ent.chord_notes[0].sustain
    return 0


def create_xml_entity_array_from_level(level: R.Level) -> list:
    """XmlEntities.createXmlEntityArrayFromLevel (notes first, stable merge by time)."""
    entities = [("note", n) for n in level.notes] + [("chord", c) for c in level.chords]
    if level.notes and level.chords:
        entities.sort(key=lambda e: e[1].time)  # Array.sortInPlaceBy (unstable in F#, ties absent in oracles)
    return entities


# ---------------------------------------------------------------------------
# XmlToSng.fs ports
# ---------------------------------------------------------------------------

class BeatConverter:
    """XmlToSng.convertBeat (closure over beatCounter/currentMeasure)."""

    def __init__(self):
        self.beat_counter = 0
        self.current_measure = -1

    def __call__(self, xml: R.Arrangement, xml_beat: R.Ebeat) -> dict:
        if xml_beat.measure >= 0:
            self.beat_counter = 0
            self.current_measure = xml_beat.measure
        else:
            self.beat_counter += 1

        if self.beat_counter == 0:
            mask = (BeatMask.FIRST_BEAT_OF_MEASURE | BeatMask.EVEN_MEASURE
                    if self.current_measure % 2 == 0
                    else BeatMask.FIRST_BEAT_OF_MEASURE)
        else:
            mask = BeatMask.NONE

        return {
            "time": ms_to_sec(xml_beat.time),
            "measure": self.current_measure,
            "beat": self.beat_counter,
            "phraseIteration": find_beat_phrase_iteration_id(xml_beat.time, xml.phrase_iterations),
            "mask": mask,
        }


def convert_phrase(xml: R.Arrangement, phrase_id: int, xml_phrase: R.Phrase) -> dict:
    """XmlToSng.convertPhrase."""
    pi_links = sum(1 for pi in xml.phrase_iterations if pi.phrase_id == phrase_id)
    return {
        "solo": 1 if xml_phrase.solo else 0,
        "disparity": 1 if xml_phrase.disparity else 0,
        "ignore": 1 if xml_phrase.ignore else 0,
        "maxDifficulty": xml_phrase.max_difficulty,
        "phraseIterationLinks": pi_links,
        "name": xml_phrase.name,
    }


def convert_phrase_extra_info(xml: R.PhraseProperty) -> dict:
    """XmlToSng.convertPhraseExtraInfo."""
    return {
        "phraseId": xml.phrase_id,
        "difficulty": xml.difficulty,
        "empty": xml.empty,
        "levelJump": xml.level_jump,
        "redundant": xml.redundant,
    }


def convert_chord(xml: R.Arrangement, xml_chord: R.ChordTemplate) -> dict:
    """XmlToSng.convertChord (SNG chord template)."""
    if xml_chord.is_arpeggio:
        mask = ChordMask.ARPEGGIO
    elif xml_chord.display_name.endswith("-nop"):
        mask = ChordMask.NOP
    else:
        mask = ChordMask.NONE
    return {
        "mask": mask,
        "frets": list(xml_chord.frets),
        "fingers": list(xml_chord.fingers),
        "notes": map_to_midi_notes(xml.metadata, xml_chord.frets),
        "name": xml_chord.name,
    }


def convert_bend_value(xml_bv: R.BendValue) -> dict:
    """XmlToSng.convertBendValue."""
    return {"time": ms_to_sec(xml_bv.time), "step": _f32(xml_bv.step), "UNK": 0}


def convert_phrase_iteration(pi_times: list, index: int, xml_pi: R.PhraseIteration) -> dict:
    """XmlToSng.convertPhraseIteration."""
    return {
        "phraseId": xml_pi.phrase_id,
        "time": ms_to_sec(xml_pi.time),
        "endTime": ms_to_sec(pi_times[index + 1]),
        "difficulty": [xml_pi.hero_levels.easy, xml_pi.hero_levels.medium, xml_pi.hero_levels.hard],
    }


def convert_nld(xml_nld: R.NewLinkedDiff) -> dict:
    """XmlToSng.convertNLD."""
    return {"levelBreak": xml_nld.level_break, "nld_phrase": list(xml_nld.phrase_ids)}


def convert_event(xml_event: R.Event) -> dict:
    """XmlToSng.convertEvent."""
    return {"time": ms_to_sec(xml_event.time), "name": xml_event.code}


def convert_tone(xml_tone: R.ToneChange) -> dict:
    """XmlToSng.convertTone."""
    return {"time": ms_to_sec(xml_tone.time), "id": xml_tone.id}


def convert_section(string_masks: list, xml: R.Arrangement, index: int, xml_section: R.Section) -> dict:
    """XmlToSng.convertSection."""
    end_time = xml.metadata.song_length if index == len(xml.sections) - 1 else xml.sections[index + 1].time
    start_pi = find_phrase_iteration_id(xml_section.time, xml.phrase_iterations)

    def find(i: int) -> int:
        if i >= len(xml.phrase_iterations) or xml.phrase_iterations[i].time >= end_time:
            return i - 1
        return find(i + 1)

    end_pi = find(start_pi + 1)
    return {
        "name": xml_section.name,
        "number": xml_section.number,
        "startTime": ms_to_sec(xml_section.time),
        "endTime": ms_to_sec(end_time),
        "startPhraseIterationId": start_pi,
        "endPhraseIterationId": end_pi,
        "stringMask": list(string_masks[index]),
    }


def convert_anchor(notes: list, note_times: list, level: R.Level,
                   xml: R.Arrangement, index: int, xml_anchor: R.Anchor) -> dict:
    """XmlToSng.convertAnchor."""
    start_time = ms_to_sec(xml_anchor.time)
    end_time = (xml.phrase_iterations[-1].time if index == len(level.anchors) - 1
                else level.anchors[index + 1].time)

    first_note_time, last_note_time = _UNINIT_FIRST_NOTE, _UNINIT_LAST_NOTE
    span = find_first_and_last_time(note_times, xml_anchor.time, end_time)
    if span is not None:
        first_index, last_index = span
        first_note = notes[first_index]
        last_note = notes[last_index]
        if first_index == 0:
            first_note_time = first_note["time"]
        else:
            prev_note = notes[first_index - 1]
            # If this anchor is at the end of a slide note, use the start time
            if (prev_note["mask"] & NoteMask.SLIDE
                    and _f32(_f32(prev_note["time"] + prev_note["sustain"]) - start_time) < _f32(0.001)):
                first_note_time = start_time
            else:
                first_note_time = first_note["time"]
        # The sustain of the last note is included, unless it is a slide/parent
        if last_note["mask"] & NoteMask.SLIDE or last_note["mask"] & NoteMask.PARENT:
            last_note_time = last_note["time"]
        else:
            last_note_time = _f32(last_note["time"] + last_note["sustain"])

    return {
        "time": start_time,
        "endTime": ms_to_sec(end_time),
        "UNK_time": first_note_time,
        "UNK_time2": last_note_time,
        "fret": xml_anchor.fret,
        "width": xml_anchor.width,
        "phraseIterationId": find_phrase_iteration_id(xml_anchor.time, xml.phrase_iterations),
    }


def convert_handshape(note_times: list, entities: list, xml_hs: R.HandShape) -> dict:
    """XmlToSng.convertHandshape (SNG FingerPrint)."""
    first_note_time, last_note_time = -1.0, -1.0
    span = find_first_and_last_time(note_times, xml_hs.start_time, xml_hs.end_time)
    if span is not None:
        first, last = span
        t = note_times[last] + get_sustain(entities[last])
        end_time = -1.0 if t >= xml_hs.end_time else ms_to_sec(t)
        first_note_time, last_note_time = ms_to_sec(note_times[first]), end_time
    return {
        "chordId": xml_hs.chord_id,
        "startTime": ms_to_sec(xml_hs.start_time),
        "endTime": ms_to_sec(xml_hs.end_time),
        "UNK_startTime": first_note_time,
        "UNK_endTime": last_note_time,
    }


def create_dnas(xml: R.Arrangement) -> list:
    """XmlToSng.createDNAs."""
    mapping = {"dna_none": DnaId.NONE, "dna_solo": DnaId.SOLO, "dna_riff": DnaId.RIFF, "dna_chord": DnaId.CHORD}
    return [
        {"time": ms_to_sec(e.time), "id": mapping[e.code]}
        for e in xml.events if e.code in mapping
    ]


def create_metadata(accu: AccuData, first_note_time: float, xml: R.Arrangement) -> dict:
    """XmlToSng.createMetaData."""
    import datetime
    conversion_date = datetime.datetime.now().strftime("%-m-%-d-%y %H:%M")
    max_score = 100000.0
    hard = accu.note_counts["hard"]
    return {
        "maxScores": max_score,
        "maxNotes": float(hard),
        "maxNotesNoIgnored": float(hard - accu.note_counts["ignored"]),
        "pointsPerNote": max_score / max(1.0, float(hard)),
        "firstBeatLength": ms_to_sec(xml.ebeats[1].time - xml.ebeats[0].time),
        "startTime": ms_to_sec(xml.start_beat),
        "capo": -1 if xml.metadata.capo <= 0 else xml.metadata.capo,
        "lastConversionDateTime": conversion_date,
        "part": xml.metadata.part,
        "songLength": ms_to_sec(xml.metadata.song_length),
        "tuning": list(xml.metadata.tuning.strings),
        "firstNoteTime": first_note_time,
        "firstNoteTime2": first_note_time,
        "maxDifficulty": len(xml.levels) - 1,
    }


# ---------------------------------------------------------------------------
# XmlToSngNote.fs ports
# ---------------------------------------------------------------------------

def _is_double_stop(template: R.ChordTemplate) -> bool:
    """Utils.isDoubleStop."""
    return sum(1 for f in template.frets if f != -1) == 2


def create_mask_for_chord_note(note: R.Note) -> int:
    """XmlToSngNote.createMaskForChordNote."""
    mask = NoteMask.NONE
    if note.fret == 0:
        mask |= NoteMask.OPEN
    if note.sustain > 0:
        mask |= NoteMask.SUSTAIN
    if note.slide_to != -1:
        mask |= NoteMask.SLIDE
    if note.slide_unpitch_to != -1:
        mask |= NoteMask.UNPITCHED_SLIDE
    if note.vibrato != 0:
        mask |= NoteMask.VIBRATO
    if note.bend_values:
        mask |= NoteMask.BEND
    if note.tap != 0:
        mask |= NoteMask.TAP
    if note.mask & _XML_CHORD_NOTE_MASK:
        if note.mask & _XML_NOTE_LINKNEXT:
            mask |= NoteMask.PARENT
        if note.mask & (1 << 1):
            mask |= NoteMask.ACCENT
        if note.mask & (1 << 8):
            mask |= NoteMask.TREMOLO
        if note.mask & (1 << 5):
            mask |= NoteMask.MUTE
        if note.mask & (1 << 2):
            mask |= NoteMask.HAMMER_ON
        if note.mask & (1 << 3):
            mask |= NoteMask.HARMONIC
        if note.mask & (1 << 6):
            mask |= NoteMask.PALM_MUTE
        if note.mask & (1 << 9):
            mask |= NoteMask.PINCH_HARMONIC
        if note.mask & (1 << 12):
            mask |= NoteMask.PLUCK
        if note.mask & (1 << 7):
            mask |= NoteMask.PULL_OFF
        if note.mask & (1 << 11):
            mask |= NoteMask.SLAP
    return mask


def create_mask_for_note(parent_note: int, is_arpeggio: bool, note: R.Note) -> int:
    """XmlToSngNote.createMaskForNote."""
    mask = NoteMask.SINGLE
    if note.fret == 0:
        mask |= NoteMask.OPEN
    if note.sustain > 0:
        mask |= NoteMask.SUSTAIN
    if note.slide_to != -1:
        mask |= NoteMask.SLIDE
    if note.slide_unpitch_to != -1:
        mask |= NoteMask.UNPITCHED_SLIDE
    if note.tap != 0:
        mask |= NoteMask.TAP
    if note.vibrato != 0:
        mask |= NoteMask.VIBRATO
    if note.bend_values:
        mask |= NoteMask.BEND
    if note.left_hand != -1:
        mask |= NoteMask.LEFT_HAND
    if parent_note != -1:
        mask |= NoteMask.CHILD
    if is_arpeggio:
        mask |= NoteMask.ARPEGGIO
    if note.mask:
        if note.mask & _XML_NOTE_LINKNEXT:
            mask |= NoteMask.PARENT
        if note.mask & (1 << 1):
            mask |= NoteMask.ACCENT
        if note.mask & (1 << 8):
            mask |= NoteMask.TREMOLO
        if note.mask & (1 << 5):
            mask |= NoteMask.MUTE
        if note.mask & (1 << 2):
            mask |= NoteMask.HAMMER_ON
        if note.mask & (1 << 3):
            mask |= NoteMask.HARMONIC
        if note.mask & (1 << 4):
            mask |= NoteMask.IGNORE
        if note.mask & (1 << 6):
            mask |= NoteMask.PALM_MUTE
        if note.mask & (1 << 9):
            mask |= NoteMask.PINCH_HARMONIC
        if note.mask & (1 << 12):
            mask |= NoteMask.PLUCK
        if note.mask & (1 << 7):
            mask |= NoteMask.PULL_OFF
        if note.mask & (1 << 13):
            mask |= NoteMask.RIGHT_HAND
        if note.mask & (1 << 11):
            mask |= NoteMask.SLAP
    return mask


def create_mask_for_chord(template: R.ChordTemplate, sustain: float,
                          chord_note_id: int, is_arpeggio: bool, chord: R.Chord) -> int:
    """XmlToSngNote.createMaskForChord."""
    mask = NoteMask.CHORD
    if _is_double_stop(template):
        mask |= NoteMask.DOUBLE_STOP
    if chord.chord_notes:
        mask |= NoteMask.CHORD_PANEL
    if template.is_arpeggio:
        mask |= NoteMask.ARPEGGIO
    if sustain > 0:
        mask |= NoteMask.SUSTAIN
    if chord_note_id != -1:
        mask |= NoteMask.CHORD_NOTES
    if is_arpeggio:
        mask |= NoteMask.ARPEGGIO
    if chord.mask:
        if chord.mask & (1 << 1):
            mask |= NoteMask.ACCENT
        if chord.mask & (1 << 2):
            mask |= NoteMask.FRET_HAND_MUTE
        if chord.mask & (1 << 3):
            mask |= NoteMask.HIGH_DENSITY
        if chord.mask & (1 << 4):
            mask |= NoteMask.IGNORE
        if chord.mask & (1 << 0):  # LinkNext -> Parent
            mask |= NoteMask.PARENT
        if chord.mask & (1 << 5):
            mask |= NoteMask.PALM_MUTE
    return mask


def _create_bend_data32(chord_note: R.Note) -> dict:
    """XmlToSngNote.createBendData32 (vendored ChordNote 'bends' slot)."""
    used = len(chord_note.bend_values or [])
    values = [convert_bend_value(chord_note.bend_values[i]) if i < used
              else {"time": 0.0, "step": 0.0, "UNK": 0}
              for i in range(32)]
    return {"bendValues": values, "count": used}


def _create_chord_notes_mask(chord_notes: list) -> list:
    """XmlToSngNote.createChordNotesMask."""
    masks = [0] * STRING_COUNT
    for note in chord_notes:
        masks[note.string] = create_mask_for_chord_note(note)
    return masks


def _create_chord_notes(pending_link_nexts: list, this_id: int,
                        accu: AccuData, chord: R.Chord) -> int:
    """XmlToSngNote.createChordNotes."""
    masks = _create_chord_notes_mask(chord.chord_notes)
    if all(m == NoteMask.NONE for m in masks):
        return -1
    slide_to = [-1] * STRING_COUNT
    slide_unpitch_to = [-1] * STRING_COUNT
    vibrato = [0] * STRING_COUNT
    empty_bend = {"time": 0.0, "step": 0.0, "UNK": 0}
    bend_data = [{"bendValues": [dict(empty_bend) for _ in range(32)], "count": 0}
                 for _ in range(STRING_COUNT)]

    for note in chord.chord_notes:
        s = note.string
        slide_to[s] = note.slide_to
        slide_unpitch_to[s] = note.slide_unpitch_to
        vibrato[s] = note.vibrato
        if note.bend_values:
            bend_data[s] = _create_bend_data32(note)
        if note.mask & _XML_NOTE_LINKNEXT:
            pending_link_nexts[s] = (note, this_id)

    chord_notes = {
        "mask": masks,
        "bends": bend_data,
        "slideTo": slide_to,
        "slideUnpitchTo": slide_unpitch_to,
        "vibrato": vibrato,
    }
    key = _chord_notes_key(chord_notes)
    if key in accu.chord_notes_map:
        return accu.chord_notes_map[key]
    cid = len(accu.chord_notes)
    accu.chord_notes.append(chord_notes)
    accu.chord_notes_map[key] = cid
    return cid


class NoteConverter:
    """XmlToSngNote.convertNote — closure state per difficulty level."""

    def __init__(self, note_times, pi_times, finger_prints, accu, flag, xml, difficulty):
        self.note_times = note_times
        self.pi_times = pi_times
        self.finger_prints = finger_prints
        self.accu = accu
        self.flag = flag
        self.xml = xml
        self.difficulty = difficulty
        self.pending_link_nexts = [(None, -1)] * STRING_COUNT
        self.previous_note = None

    def __call__(self, index: int, xml_ent) -> dict:
        xml = self.xml
        level = xml.levels[self.difficulty]
        time_code = get_time_code(xml_ent)
        time_seconds = ms_to_sec(time_code)

        pi_id = find_phrase_iteration_id(time_code, xml.phrase_iterations)
        phrase_iteration = xml.phrase_iterations[pi_id]
        phrase_id = phrase_iteration.phrase_id
        anchor = find_anchor(time_code, level.anchors)
        section_id = find_section_id(time_code, xml.sections)

        this = index
        previous = -1 if (index == 0 or self.note_times[index - 1] < phrase_iteration.time) else this - 1
        next_ = -1 if (index == len(self.note_times) - 1
                       or self.note_times[index + 1] >= self.pi_times[pi_id + 1]) else this + 1

        fp_ids = [
            find_finger_print_id(time_seconds, self.finger_prints[0]),
            find_finger_print_id(time_seconds, self.finger_prints[1]),
        ]
        is_arpeggio = fp_ids[1] != -1

        if xml_ent[0] == "note":
            note = xml_ent[1]
            s = note.string
            parent_note, parent_id = self.pending_link_nexts[s]
            self.pending_link_nexts[s] = (None, -1)
            # Child note only if within 2ms of the parent sustain end
            parent = parent_id if (parent_id != -1
                                   and note.time - (parent_note.time + parent_note.sustain) <= 2) else -1

            bend_values = ([convert_bend_value(bv) for bv in note.bend_values[:32]]
                           if note.bend_values else [])

            if note.mask & _XML_NOTE_LINKNEXT:
                self.pending_link_nexts[s] = (note, this)
            mask = create_mask_for_note(parent, is_arpeggio, note)

            if note.slide_to != -1:
                self.accu.anchor_extensions[self.difficulty].append(
                    {"time": ms_to_sec(time_code + note.sustain), "fret": note.slide_to}
                )

            self._update_string_mask(section_id, s)
            data = {
                "string": note.string, "fret": note.fret, "mask": mask, "parent": parent,
                "bendValues": bend_values, "slideTo": note.slide_to, "unpSlide": note.slide_unpitch_to,
                "leftHand": note.left_hand, "vibrato": note.vibrato,
                "sustain": ms_to_sec(note.sustain), "maxBend": _f32(note.max_bend),
                "pickDirection": 1 if (note.mask & _XML_NOTE_PICKDIRECTION) else 0,
                "tap": note.tap if note.tap > 0 else -1,
                "slap": 1 if (note.mask & (1 << 11)) else -1,
                "pluck": 1 if (note.mask & (1 << 12)) else -1,
                "chordId": -1, "chordNoteId": -1,
            }
        else:
            chord = xml_ent[1]
            template = xml.chord_templates[chord.chord_id]
            if chord.chord_notes:
                for cn in chord.chord_notes:
                    self._update_string_mask(section_id, cn.string)
                sustain = ms_to_sec(chord.chord_notes[0].sustain)
                chord_note_id = _create_chord_notes(self.pending_link_nexts, this, self.accu, chord)
            else:
                sustain = 0.0
                chord_note_id = -1
            mask = create_mask_for_chord(template, sustain, chord_note_id, is_arpeggio, chord)
            data = {
                "mask": mask, "chordId": chord.chord_id, "chordNoteId": chord_note_id,
                "sustain": sustain,
                "string": -1, "fret": -1, "parent": -1, "bendValues": [],
                "slideTo": -1, "unpSlide": -1, "leftHand": -1, "tap": -1,
                "pickDirection": -1, "slap": -1, "pluck": -1, "vibrato": 0, "maxBend": 0.0,
            }

        # The initial note which is used for calculating the hash
        initial = {
            "mask": data["mask"],
            "flags": 0,
            "hash": 0,
            "time": time_seconds,
            "string": data["string"],
            "fret": data["fret"],
            "anchorFret": anchor.fret,
            "anchorWidth": anchor.width,
            "chordId": data["chordId"],
            "chordNoteId": data["chordNoteId"],
            "phraseId": phrase_id,
            "phraseIterationId": pi_id,
            "fingerPrintId": fp_ids,
            "nextIterNote": 0,
            "prevIterNote": 0,
            "parentPrevNote": 0,
            "slideTo": data["slideTo"],
            "slideUnpitchTo": data["unpSlide"],
            "leftHand": data["leftHand"],
            "tap": data["tap"],
            "pickDirection": data["pickDirection"],
            "slap": data["slap"],
            "pluck": data["pluck"],
            "vibrato": data["vibrato"],
            "sustain": data["sustain"],
            "bend_time": data["maxBend"],
            "bends": data["bendValues"],
        }

        is_ignore = bool(data["mask"] & NoteMask.IGNORE)
        flags = self.flag(self.previous_note, initial)
        self.accu.add_note(pi_id, self.difficulty, phrase_iteration.hero_levels, is_ignore)
        self.previous_note = initial

        final = dict(initial)
        final["flags"] = flags
        final["hash"] = hash_note(initial)
        final["nextIterNote"] = _u16(next_)
        final["prevIterNote"] = _u16(previous)
        final["parentPrevNote"] = _u16(data["parent"])
        # storage conversions for uint32/int32-ul fields
        final["chordId"] = _u32(data["chordId"])
        final["chordNoteId"] = _u32(data["chordNoteId"])
        final["fingerPrintId"] = [_u16(v) for v in fp_ids]
        return final

    def _update_string_mask(self, section_id: int, note_string: int) -> None:
        masks = self.accu.string_masks[section_id]
        masks[self.difficulty] = (masks[self.difficulty] | (1 << note_string)) & 0xFF


# ---------------------------------------------------------------------------
# XmlToSngLevel.fs / ConvertInstrumental.fs ports
# ---------------------------------------------------------------------------

def convert_level(accu: AccuData, pi_times: list, xml: R.Arrangement, xml_level: R.Level) -> dict:
    """XmlToSngLevel.convertLevel."""
    difficulty = xml_level.difficulty
    entities = create_xml_entity_array_from_level(xml_level)
    note_times = [get_time_code(e) for e in entities]
    is_arpeggio_fp = lambda fp: xml.chord_templates[fp["chordId"]].is_arpeggio

    fingerprints = [convert_handshape(note_times, entities, hs) for hs in xml_level.hand_shapes]
    arpeggios = [fp for fp in fingerprints if is_arpeggio_fp(fp)]
    hand_shapes = [fp for fp in fingerprints if not is_arpeggio_fp(fp)]

    converter = NoteConverter(note_times, pi_times, [hand_shapes, arpeggios], accu,
                              flag_on_anchor_change, xml, difficulty)
    notes = [converter(i, e) for i, e in enumerate(entities)]

    anchors = [convert_anchor(notes, note_times, xml_level, xml, i, a)
               for i, a in enumerate(xml_level.anchors)]

    pi_notes_all = accu.notes_in_pi_all[difficulty]
    average_notes = []
    for phrase_id in range(len(xml.phrases)):
        counts = [float(n) for i, n in enumerate(pi_notes_all)
                  if xml.phrase_iterations[i].phrase_id == phrase_id]
        if counts:
            avg = _f32(sum(counts) / len(counts))
        else:
            avg = 0.0
        average_notes.append(avg)

    chords = [
        {
            "time": _f32(c.time / 1000.0),  # XML time code ms -> seconds
            "chordId": c.chord_id,
            "accent": bool(c.mask & 0b10),
        }
        for c in xml_level.chords
    ]

    return {
        "difficulty": difficulty,
        "anchors": anchors,
        "anchor_extensions": accu.anchor_extensions[difficulty],
        "fingerprints": [hand_shapes, arpeggios],
        "notes": notes,
        "chords": chords,
        "averageNotesPerIter": average_notes,
        "notesInIterCountNoIgnored": accu.notes_in_pi_excl[difficulty],
        "notesInIterCount": accu.notes_in_pi_all[difficulty],
    }


def create_phrase_iteration_times_array(xml: R.Arrangement) -> list:
    """ConvertInstrumental.createPhraseIterationTimesArray."""
    return [pi.time for pi in xml.phrase_iterations] + [xml.metadata.song_length]


def process_string_masks(string_masks: list, max_diff: int) -> None:
    """ConvertInstrumental.processStringMasks."""
    for s in range(len(string_masks) - 1):
        for d in range(max_diff):  # F#: 0 to maxDiff - 1 (inclusive)
            string_masks[s][d] = (string_masks[s][d] | string_masks[s + 1][d]) & 0xFF


def xml_to_sng(xml: R.Arrangement) -> dict:
    """ConvertInstrumental.xmlToSng (sequential levels: F# Array.Parallel.map
    chord-ID order race recorded in tests/oracle/volatile_fields.json)."""
    accu = AccuData.init(xml)
    pi_times = create_phrase_iteration_times_array(xml)
    beat_converter = BeatConverter()

    beats = [beat_converter(xml, b) for b in xml.ebeats]
    phrases = [convert_phrase(xml, i, p) for i, p in enumerate(xml.phrases)]
    phrase_extra_info = ([convert_phrase_extra_info(p) for p in xml.phrase_properties]
                         if xml.phrase_properties is not None else [])
    chords = [convert_chord(xml, c) for c in xml.chord_templates]
    phrase_iterations = [convert_phrase_iteration(pi_times, i, pi)
                         for i, pi in enumerate(xml.phrase_iterations)]
    nlds = [convert_nld(n) for n in xml.new_linked_diffs]
    events = [convert_event(e) for e in xml.events]
    tones = [convert_tone(t) for t in xml.tones]
    dnas = create_dnas(xml)
    levels = [convert_level(accu, pi_times, xml, lvl) for lvl in xml.levels]

    process_string_masks(accu.string_masks, len(xml.levels))

    first_note_time = min(
        (lvl["notes"][0]["time"] for lvl in levels if lvl["notes"]),
        default=_f32(3.4028234663852886e38),
    )

    sections = [convert_section(accu.string_masks, xml, i, s) for i, s in enumerate(xml.sections)]
    metadata = create_metadata(accu, first_note_time, xml)

    return {
        "beats": beats,
        "phrases": phrases,
        "chordTemplates": chords,
        "chordNotes": accu.chord_notes,
        "vocals": [],
        # required by the vendored _Song Struct on build (If(vocals > 0));
        # absent again after parse, matching the oracle container
        "symbols": {"header": [], "texture": [], "definition": []},
        "phraseIterations": phrase_iterations,
        "phraseExtraInfos": phrase_extra_info,
        "newLinkedDiffs": nlds,
        "actions": [],
        "events": events,
        "tones": tones,
        "dna": dnas,
        "sections": sections,
        "levels": levels,
        "metadata": metadata,
    }
