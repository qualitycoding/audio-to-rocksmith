"""XML arrangement reader — Python port of the C# IXmlSerializable.ReadXml bodies
(Rocksmith2014.XML @ b87c9a3, S-021/D-016).  One reader function per C# entity;
C# names referenced in docstrings.  All time codes are integer milliseconds,
parsed with the same 3-decimal truncation as ``Utils.TimeCodeFromFloatString``.
"""

from __future__ import annotations

import xml.etree.ElementTree as ET
from dataclasses import dataclass, field


def time_code_from_float_string(s: str) -> int:
    """Utils.TimeCodeFromFloatString: keep at most 3 decimals, zero-padded right."""
    sep = s.find(".")
    if sep == -1:
        return int(s) * 1000
    whole = s[:sep]
    decimals = s[sep + 1 : sep + 4].ljust(3, "0")
    return int(whole + decimals)


def _parse_binary(text: str) -> int:
    """Utils.ParseBinary: 1 unless first char sorts below '1'."""
    return 1 if ord(text[0]) - ord("0") >= 1 else 0


# ---------------------------------------------------------------------------
# Entities (defaults match the C# property initialisers)
# ---------------------------------------------------------------------------

@dataclass
class BendValue:
    time: int = 0          # ms
    step: float = 0.0      # float32 in F#; stored as Python float


@dataclass
class Note:
    time: int = 0
    sustain: int = 0
    fret: int = 0
    left_hand: int = -1
    slide_to: int = -1
    slide_unpitch_to: int = -1
    string: int = 0
    tap: int = 0
    vibrato: int = 0       # byte
    mask: int = 0          # XML.NoteMask ushort
    max_bend: float = 0.0
    bend_values: list | None = None  # None when no <bendValues> element (C# null)


@dataclass
class Chord:
    time: int = 0
    chord_id: int = 0      # short
    mask: int = 0          # XML.ChordMask byte
    chord_notes: list | None = None  # list[Note] or None (C# null)


@dataclass
class ChordTemplate:
    name: str = ""
    display_name: str = ""
    fingers: list = field(default_factory=lambda: [-1] * 6)
    frets: list = field(default_factory=lambda: [-1] * 6)

    @property
    def is_arpeggio(self) -> bool:
        # ChordTemplate.DisplayName setter
        return self.display_name.endswith("-arp")


@dataclass
class Ebeat:
    time: int = 0
    measure: int = -1


@dataclass
class Phrase:
    disparity: bool = False
    ignore: bool = False
    solo: bool = False
    max_difficulty: int = 0
    name: str = ""


@dataclass
class HeroLevels:
    easy: int = 0
    medium: int = 0
    hard: int = 0


@dataclass
class PhraseIteration:
    time: int = 0
    phrase_id: int = 0
    variation: str | None = None
    hero_levels: HeroLevels = field(default_factory=HeroLevels)


@dataclass
class PhraseProperty:
    phrase_id: int = 0
    redundant: int = 0
    level_jump: int = 0
    empty: int = 0
    difficulty: int = 0


@dataclass
class Section:
    name: str = ""
    number: int = 0
    time: int = 0


@dataclass
class HandShape:
    chord_id: int = 0
    start_time: int = 0
    end_time: int = 0


@dataclass
class Anchor:
    fret: int = 0
    time: int = 0
    width: int = 0


@dataclass
class Level:
    difficulty: int = -1
    notes: list = field(default_factory=list)
    chords: list = field(default_factory=list)
    anchors: list = field(default_factory=list)
    hand_shapes: list = field(default_factory=list)


@dataclass
class Tuning:
    strings: list = field(default_factory=lambda: [0] * 6)  # int16[6]


@dataclass
class ArrangementProperties:
    represent: bool = False
    bonus_arr: bool = False
    standard_tuning: bool = False
    non_standard_chords: bool = False
    barre_chords: bool = False
    power_chords: bool = False
    drop_d_power: bool = False
    open_chords: bool = False
    finger_picking: bool = False
    pick_direction: bool = False
    double_stops: bool = False
    palm_mutes: bool = False
    harmonics: bool = False
    pinch_harmonics: bool = False
    hopo: bool = False
    tremolo: bool = False
    slides: bool = False
    unpitched_slides: bool = False
    bends: bool = False
    tapping: bool = False
    vibrato: bool = False
    fret_hand_mutes: bool = False
    slap_pop: bool = False
    two_finger_picking: bool = False
    fifths_and_octaves: bool = False
    syncopation: bool = False
    bass_pick: bool = False
    sustain: bool = False
    path_lead: bool = False
    path_rhythm: bool = False
    path_bass: bool = False


@dataclass
class MetaData:
    arrangement: str | None = None
    part: int = 0
    cent_offset: float = 0.0
    song_length: int = 0
    average_tempo: float = 120.0
    tuning: Tuning = field(default_factory=Tuning)
    capo: int = 0
    title: str | None = None
    title_sort: str | None = None
    artist_name: str | None = None
    artist_name_sort: str | None = None
    album_name: str | None = None
    album_name_sort: str | None = None
    album_year: int = 0
    album_art: str | None = None
    arrangement_properties: ArrangementProperties = field(default_factory=ArrangementProperties)
    last_conversion_date_time: str | None = None


@dataclass
class Event:
    code: str = ""
    time: int = 0


@dataclass
class ToneChange:
    time: int = 0
    id: int = 0
    name: str = ""


@dataclass
class NewLinkedDiff:
    level_break: int = -1
    ratio: str | None = None
    phrase_ids: list = field(default_factory=list)


@dataclass
class Arrangement:
    version: int = 0
    metadata: MetaData = field(default_factory=MetaData)
    ebeats: list = field(default_factory=list)
    phrases: list = field(default_factory=list)
    phrase_iterations: list = field(default_factory=list)
    phrase_properties: list | None = None   # C#: null unless <phraseProperties> seen
    sections: list = field(default_factory=list)
    new_linked_diffs: list = field(default_factory=list)
    events: list = field(default_factory=list)
    chord_templates: list = field(default_factory=list)
    levels: list = field(default_factory=list)
    tones: list = field(default_factory=list)  # ToneChange list (Tones.Changes)

    @property
    def start_beat(self) -> int:
        # InstrumentalArrangement.StartBeat
        return self.ebeats[0].time if self.ebeats else 0


# ---------------------------------------------------------------------------
# ReadXml ports
# ---------------------------------------------------------------------------

def _read_note(el: ET.Element) -> Note:
    """Note.ReadXml."""
    n = Note()
    for k, v in el.attrib.items():
        if k == "time":
            n.time = time_code_from_float_string(v)
        elif k == "sustain":
            n.sustain = time_code_from_float_string(v)
        elif k == "fret":
            n.fret = int(v)
        elif k == "leftHand":
            n.left_hand = int(v)
        elif k == "slideTo":
            n.slide_to = int(v)
        elif k == "slideUnpitchTo":
            n.slide_unpitch_to = int(v)
        elif k == "string":
            n.string = int(v)
        elif k == "vibrato":
            n.vibrato = int(v)
        elif k == "tap":
            n.tap = int(v)
        elif k == "bend":
            n.max_bend = float(v)
        elif k == "linkNext":
            n.mask |= _parse_binary(v)
        elif k == "accent":
            n.mask |= _parse_binary(v) << 1
        elif k == "hammerOn":
            n.mask |= _parse_binary(v) << 2
        elif k == "harmonic":
            n.mask |= _parse_binary(v) << 3
        elif k == "ignore":
            n.mask |= _parse_binary(v) << 4
        elif k == "mute":
            n.mask |= _parse_binary(v) << 5
        elif k == "palmMute":
            n.mask |= _parse_binary(v) << 6
        elif k == "pullOff":
            n.mask |= _parse_binary(v) << 7
        elif k == "tremolo":
            n.mask |= _parse_binary(v) << 8
        elif k == "harmonicPinch":
            n.mask |= _parse_binary(v) << 9
        elif k == "pickDirection":
            n.mask |= _parse_binary(v) << 10
        elif k == "slap":
            if int(v) != -1:
                n.mask |= 1 << 11
        elif k == "pluck":
            if int(v) != -1:
                n.mask |= 1 << 12
        elif k == "rightHand":
            if int(v) != -1:
                n.mask |= 1 << 13
    bv = el.find("bendValues")
    if bv is not None:
        n.bend_values = [
            BendValue(
                time=time_code_from_float_string(b.attrib["time"]),
                step=float(b.attrib["step"]),
            )
            for b in bv.findall("bendValue")
        ]
    return n


def _read_chord(el: ET.Element) -> Chord:
    """Chord.ReadXml."""
    c = Chord()
    for k, v in el.attrib.items():
        if k == "time":
            c.time = time_code_from_float_string(v)
        elif k == "chordId":
            c.chord_id = int(v)
        elif k == "linkNext":
            c.mask |= _parse_binary(v)
        elif k == "accent":
            c.mask |= _parse_binary(v) << 1
        elif k == "fretHandMute":
            c.mask |= _parse_binary(v) << 2
        elif k == "highDensity":
            c.mask |= _parse_binary(v) << 3
        elif k == "ignore":
            c.mask |= _parse_binary(v) << 4
        elif k == "palmMute":
            c.mask |= _parse_binary(v) << 5
        elif k == "hopo":
            c.mask |= _parse_binary(v) << 6
    cn = el.find("chordNote")
    if cn is not None:
        c.chord_notes = [_read_note(e) for e in el.findall("chordNote")]
    return c


def _read_chord_template(el: ET.Element) -> ChordTemplate:
    """ChordTemplate.ReadXml."""
    ct = ChordTemplate()
    for k, v in el.attrib.items():
        if k == "chordName":
            ct.name = v
        elif k == "displayName":
            ct.display_name = v
        elif k.startswith("finger"):
            ct.fingers[int(k[6:])] = int(v)
        elif k.startswith("fret"):
            ct.frets[int(k[4:])] = int(v)
    return ct


def _read_ebeat(el: ET.Element) -> Ebeat:
    return Ebeat(
        time=time_code_from_float_string(el.attrib["time"]),
        measure=int(el.attrib.get("measure", "-1")),
    )


def _read_phrase(el: ET.Element) -> Phrase:
    """Phrase.ReadXml."""
    p = Phrase()
    for k, v in el.attrib.items():
        if k == "disparity":
            p.disparity = bool(_parse_binary(v))
        elif k == "ignore":
            p.ignore = bool(_parse_binary(v))
        elif k == "solo":
            p.solo = bool(_parse_binary(v))
        elif k == "maxDifficulty":
            p.max_difficulty = int(v)
        elif k == "name":
            p.name = v
    return p


def _read_hero_levels(el: ET.Element) -> HeroLevels:
    """HeroLevels.ReadXml."""
    h = HeroLevels()
    for hl in el.findall("heroLevel"):
        hero = int(hl.attrib["hero"])
        difficulty = int(hl.attrib["difficulty"])
        if hero == 1:
            h.easy = difficulty
        elif hero == 2:
            h.medium = difficulty
        elif hero == 3:
            h.hard = difficulty
    if h.hard == 0 and h.medium != 0:
        h.hard = h.medium
    return h


def _read_phrase_iteration(el: ET.Element) -> PhraseIteration:
    pi = PhraseIteration(
        time=time_code_from_float_string(el.attrib["time"]),
        phrase_id=int(el.attrib["phraseId"]),
        variation=el.attrib.get("variation"),
    )
    hl = el.find("heroLevels")
    if hl is not None:
        pi.hero_levels = _read_hero_levels(hl)
    return pi


def _read_phrase_property(el: ET.Element) -> PhraseProperty:
    return PhraseProperty(
        phrase_id=int(el.attrib.get("phraseId", "0")),
        redundant=int(el.attrib.get("redundant", "0")),
        level_jump=int(el.attrib.get("levelJump", "0")),
        empty=int(el.attrib.get("empty", "0")),
        difficulty=int(el.attrib.get("difficulty", "0")),
    )


def _read_section(el: ET.Element) -> Section:
    return Section(
        name=el.attrib.get("name", ""),
        number=int(el.attrib.get("number", "0")),
        time=time_code_from_float_string(el.attrib.get("startTime", "0")),
    )


def _read_hand_shape(el: ET.Element) -> HandShape:
    return HandShape(
        chord_id=int(el.attrib["chordId"]),
        start_time=time_code_from_float_string(el.attrib["startTime"]),
        end_time=time_code_from_float_string(el.attrib["endTime"]),
    )


def _read_anchor(el: ET.Element) -> Anchor:
    return Anchor(
        time=time_code_from_float_string(el.attrib["time"]),
        fret=int(el.attrib["fret"]),
        width=int(float(el.attrib["width"])),  # (sbyte)float.Parse
    )


def _read_event(el: ET.Element) -> Event:
    return Event(
        time=time_code_from_float_string(el.attrib["time"]),
        code=el.attrib.get("code", ""),
    )


def _read_tone_change(el: ET.Element) -> ToneChange:
    id_attr = el.attrib.get("id")
    return ToneChange(
        time=time_code_from_float_string(el.attrib["time"]),
        id=int(id_attr) if id_attr else 0,
        name=el.attrib.get("name", ""),
    )


def _read_new_linked_diff(el: ET.Element) -> NewLinkedDiff:
    nld = NewLinkedDiff(
        level_break=int(el.attrib.get("levelBreak", "-1")),
        ratio=el.attrib.get("ratio"),
    )
    nld.phrase_ids = [int(p.attrib["id"]) for p in el.findall("nld_phrase")]
    return nld


def _read_level(el: ET.Element) -> Level:
    """Level.ReadXml."""
    lvl = Level(difficulty=int(el.attrib.get("difficulty", "-1")))
    for child in el:
        if child.tag == "notes":
            lvl.notes = [_read_note(n) for n in child.findall("note")]
        elif child.tag == "chords":
            lvl.chords = [_read_chord(c) for c in child.findall("chord")]
        elif child.tag == "anchors":
            lvl.anchors = [_read_anchor(a) for a in child.findall("anchor")]
        elif child.tag == "handShapes":
            lvl.hand_shapes = [_read_hand_shape(h) for h in child.findall("handShape")]
    return lvl


def _read_tuning(el: ET.Element) -> Tuning:
    return Tuning(strings=[int(el.attrib.get(f"string{i}", "0")) for i in range(6)])


def _read_arrangement_properties(el: ET.Element) -> ArrangementProperties:
    """ArrangementProperties.ReadXml (attribute names as written by the C#)."""
    names = {
        "represent": "represent", "bonusArr": "bonus_arr", "standardTuning": "standard_tuning",
        "nonStandardChords": "non_standard_chords", "barreChords": "barre_chords",
        "powerChords": "power_chords", "dropDPower": "drop_d_power", "openChords": "open_chords",
        "fingerPicking": "finger_picking", "pickDirection": "pick_direction",
        "doubleStops": "double_stops", "palmMutes": "palm_mutes", "harmonics": "harmonics",
        "pinchHarmonics": "pinch_harmonics", "hopo": "hopo", "tremolo": "tremolo",
        "slides": "slides", "unpitchedSlides": "unpitched_slides", "bends": "bends",
        "tapping": "tapping", "vibrato": "vibrato", "fretHandMutes": "fret_hand_mutes",
        "slapPop": "slap_pop", "twoFingerPicking": "two_finger_picking",
        "fifthsAndOctaves": "fifths_and_octaves", "syncopation": "syncopation",
        "bassPick": "bass_pick", "sustain": "sustain", "pathLead": "path_lead",
        "pathRhythm": "path_rhythm", "pathBass": "path_bass",
    }
    ap = ArrangementProperties()
    for attr, pyname in names.items():
        v = el.attrib.get(attr)
        if v is not None:
            setattr(ap, pyname, _parse_binary(v) == 1)
    return ap


def read_arrangement(root: ET.Element) -> Arrangement:
    """InstrumentalArrangement.ReadXml (element order independent)."""
    arr = Arrangement(version=int(root.attrib.get("version", "0")))
    md = arr.metadata
    for el in root:
        tag = el.tag
        if tag == "title":
            md.title = el.text or ""
        elif tag == "arrangement":
            md.arrangement = el.text or ""
        elif tag == "part":
            md.part = int(el.text or "0")
        elif tag == "centOffset":
            md.cent_offset = float(el.text or "0")
        elif tag == "songLength":
            md.song_length = time_code_from_float_string((el.text or "0").strip())
        elif tag == "songNameSort":
            md.title_sort = el.text or ""
        elif tag == "averageTempo":
            md.average_tempo = float(el.text or "0")
        elif tag == "tuning":
            md.tuning = _read_tuning(el)
        elif tag == "capo":
            md.capo = int(el.text or "0")
        elif tag == "artistName":
            md.artist_name = el.text or ""
        elif tag == "artistNameSort":
            md.artist_name_sort = el.text or ""
        elif tag == "albumName":
            md.album_name = el.text or ""
        elif tag == "albumNameSort":
            md.album_name_sort = el.text or ""
        elif tag == "albumYear":
            text = el.text or ""
            if text:
                md.album_year = int(text)
        elif tag == "albumArt":
            md.album_art = el.text or ""
        elif tag == "arrangementProperties":
            md.arrangement_properties = _read_arrangement_properties(el)
        elif tag == "lastConversionDateTime":
            md.last_conversion_date_time = el.text or ""
        elif tag == "phrases":
            arr.phrases = [_read_phrase(p) for p in el.findall("phrase")]
        elif tag == "phraseIterations":
            arr.phrase_iterations = [_read_phrase_iteration(p) for p in el.findall("phraseIteration")]
        elif tag == "newLinkedDiffs":
            arr.new_linked_diffs = [_read_new_linked_diff(n) for n in el.findall("newLinkedDiff")]
        elif tag == "phraseProperties":
            arr.phrase_properties = [_read_phrase_property(p) for p in el.findall("phraseProperty")]
        elif tag == "chordTemplates":
            arr.chord_templates = [_read_chord_template(c) for c in el.findall("chordTemplate")]
        elif tag == "ebeats":
            arr.ebeats = [_read_ebeat(e) for e in el.findall("ebeat")]
        elif tag == "tones":
            arr.tones = [_read_tone_change(t) for t in el.findall("tone")]
        elif tag == "sections":
            arr.sections = [_read_section(s) for s in el.findall("section")]
        elif tag == "events":
            arr.events = [_read_event(e) for e in el.findall("event")]
        elif tag == "levels":
            arr.levels = [_read_level(l) for l in el.findall("level")]
        # transcriptionTrack / linkedDiffs / tone names: not needed for SNG conversion
    return arr
