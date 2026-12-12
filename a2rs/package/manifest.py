"""a2rs.package.manifest — manifest JSON attributes (S-022, D-010).

Python port of Rocksmith2014.NET ``Manifest.AttributesCreation`` (iteration
version 2, DD off) for instrumental arrangements.  ``create(project, arr)``
returns the manifest entry dict (``{"Entries": {pid: {"Attributes": ...}},
"ModelName": ..., "IterationVersion": 2, "InsertRoot": ...}``).
"""

from __future__ import annotations

import json
import math
import xml.etree.ElementTree as ET
from pathlib import Path

from a2rs.sng import from_xml
from a2rs.types import ArrangementInput, Project

# NoteMask bit flags (Rocksmith2014.SNG Types/Masks.fs)
CHORD = 0x2
OPEN = 0x4
FRET_HAND_MUTE = 0x8
TREMOLO = 0x10
HARMONIC = 0x20
PALM_MUTE = 0x40
SLAP = 0x80
PLUCK = 0x100
HAMMER_ON = 0x200
PULL_OFF = 0x400
SLIDE = 0x800
BEND = 0x1000
SUSTAIN = 0x2000
TAP = 0x4000
PINCH_HARMONIC = 0x8000
VIBRATO = 0x10000
MUTE = 0x20000
IGNORE = 0x40000
UNPITCHED_SLIDE = 0x400000
SINGLE = 0x800000
CHORD_NOTES = 0x1000000
DOUBLE_STOP = 0x2000000
ACCENT = 0x4000000

CHORD_NOTES_DOUBLE_STOP = DOUBLE_STOP | CHORD_NOTES

# ChordMask
CHORD_MASK_ARPEGGIO = 0x1

# DNA ids
DNA_NONE = 0
DNA_SOLO = 1
DNA_RIFF = 2
DNA_CHORD = 3

_ARRANGEMENT_PROPERTIES = [
    "standardTuning", "nonStandardChords", "barreChords", "powerChords",
    "dropDPower", "openChords", "fingerPicking", "pickDirection",
    "doubleStops", "palmMutes", "harmonics", "pinchHarmonics", "hopo",
    "tremolo", "slides", "unpitchedSlides", "bends", "tapping", "vibrato",
    "fretHandMutes", "slapPop", "twoFingerPicking", "fifthsAndOctaves",
    "syncopation", "sustain", "pathBass",
]

_SECTION_UI_NAMES = {
    "fadein": "$[34276] Fade In [1]",
    "fadeout": "$[34277] Fade Out [1]",
    "buildup": "$[34278] Buildup [1]",
    "chorus": "$[34279] Chorus [1]",
    "hook": "$[34280] Hook [1]",
    "head": "$[34281] Head [1]",
    "bridge": "$[34282] Bridge [1]",
    "ambient": "$[34283] Ambient [1]",
    "breakdown": "$[34284] Breakdown [1]",
    "interlude": "$[34285] Interlude [1]",
    "intro": "$[34286] Intro [1]",
    "melody": "$[34287] Melody [1]",
    "modbridge": "$[34288] Modulated Bridge [1]",
    "modchorus": "$[34289] Modulated Chorus [1]",
    "modverse": "$[34290] Modulated Verse [1]",
    "outro": "$[34291] Outro [1]",
    "postbrdg": "$[34292] Post Bridge [1]",
    "postchorus": "$[34293] Post Chorus [1]",
    "postvs": "$[34294] Post Verse [1]",
    "prebrdg": "$[34295] Pre Bridge [1]",
    "prechorus": "$[34296] Pre Chorus [1]",
    "preverse": "$[34297] Pre Verse [1]",
    "riff": "$[34298] Riff [1]",
    "silence": "$[34299] Silence [1]",
    "solo": "$[34300] Solo [1]",
    "transition": "$[34301] Transition [1]",
    "vamp": "$[34302] Vamp [1]",
    "variation": "$[34303] Variation [1]",
    "verse": "$[34304] Verse [1]",
    "tapping": "$[34305] Tapping [1]",
    "noguitar": "$[6091] No Guitar [1]",
}


def _arrangement_name(arr: ArrangementInput) -> str:
    return "bass" if arr.route_mask == 4 else "lead"


def _load(project: Project, arr: ArrangementInput):
    xml = ET.parse(Path(arr.xml)).getroot()
    song = from_xml(xml)
    props = xml.find("arrangementProperties")
    prop = {name: int(props.get(name, "0")) for name in _ARRANGEMENT_PROPERTIES}
    average_tempo = float(xml.findtext("averageTempo") or 0.0)
    hero = {int(h.get("hero")): int(h.get("difficulty"))
            for h in xml.findall("heroLevel")}
    tone = json.loads(Path(arr.tone).read_text(encoding="utf-8"))
    return xml, song, prop, average_tempo, hero, tone


def _get_dna_time(song, dna_id: int) -> float:
    dnas = song.dna

    def find(index, wanted):
        for i in range(index, len(dnas)):
            if dnas[i].id == wanted:
                return i
        return -1

    def total(i, time):
        nxt = find(i, dna_id)
        if nxt == -1:
            return time
        none = find(nxt, DNA_NONE)
        if none == -1:
            return time + (song.metadata.songLength - dnas[nxt].time)
        return total(none, time + (dnas[none].time - dnas[nxt].time))

    return round(total(0, 0.0), 3)


def _note_counts(song, hero) -> dict:
    counts = {"easy": 0, "medium": 0, "hard": 0}
    hero_name = {1: "easy", 2: "medium", 3: "hard"}
    for level in song.levels:
        for note in level.notes:
            for hero_id, name in hero_name.items():
                if hero.get(hero_id) == level.difficulty:
                    counts[name] += 1
    return counts


def _difficulties(prop, counts, song_length) -> dict:
    slides_coeff = 4 if prop["pathBass"] else 1
    tech = (
        prop["nonStandardChords"]
        + 3 * prop["barreChords"]
        + (prop["powerChords"] or prop["doubleStops"])
        + prop["dropDPower"]
        + 2 * prop["openChords"]
        + prop["fingerPicking"]
        + prop["twoFingerPicking"]
        + prop["palmMutes"]
        + 2 * prop["harmonics"]
        + 3 * prop["pinchHarmonics"]
        + prop["hopo"]
        + prop["tremolo"]
        + slides_coeff * prop["slides"]
        + prop["unpitchedSlides"]
        + 3 * prop["bends"]
        + 4 * prop["tapping"]
        + 2 * prop["vibrato"]
        + prop["fretHandMutes"]
        + prop["slapPop"]
        + prop["sustain"]
        + prop["fifthsAndOctaves"]
        + prop["syncopation"]
    )
    if tech <= 5:
        tech += 4
    length = float(song_length)
    return {
        "hard": round(tech * counts["hard"] / length / 100.0, 9),
        "medium": round(tech * counts["medium"] / length / 50.0, 9),
        "easy": round(tech * counts["easy"] / length / 25.0, 9),
    }


def _dynamic_visual_density(levels: int, scroll_speed: float):
    floor_limit = 0.5
    begin = 5.0
    end = min(max(scroll_speed, floor_limit), begin)
    max_level = min(levels, 20) - 1
    factor = (end / begin) ** (1.0 / max_level) if max_level > 0 else 1.0
    out = []
    for i in range(20):
        if i >= max_level:
            out.append(float(end))
        else:
            out.append(round(begin * factor**i, 1))
    return out


def _convert_arrangement_properties(prop, arr: ArrangementInput) -> dict:
    is_main = arr.priority == 0
    route_mask = arr.route_mask
    return {
        "represent": 1 if is_main else 0,
        "bonusArr": 1 if arr.priority == 2 else 0,
        "standardTuning": prop["standardTuning"],
        "nonStandardChords": prop["nonStandardChords"],
        "barreChords": prop["barreChords"],
        "powerChords": prop["powerChords"],
        "dropDPower": prop["dropDPower"],
        "openChords": prop["openChords"],
        "fingerPicking": prop["fingerPicking"],
        "pickDirection": prop["pickDirection"],
        "doubleStops": prop["doubleStops"],
        "palmMutes": prop["palmMutes"],
        "harmonics": prop["harmonics"],
        "pinchHarmonics": prop["pinchHarmonics"],
        "hopo": prop["hopo"],
        "tremolo": prop["tremolo"],
        "slides": prop["slides"],
        "unpitchedSlides": prop["unpitchedSlides"],
        "bends": prop["bends"],
        "tapping": prop["tapping"],
        "vibrato": prop["vibrato"],
        "fretHandMutes": prop["fretHandMutes"],
        "slapPop": prop["slapPop"],
        "twoFingerPicking": prop["twoFingerPicking"],
        "fifthsAndOctaves": prop["fifthsAndOctaves"],
        "syncopation": prop["syncopation"],
        "bassPick": 1 if arr.bass_picked else 0,
        "sustain": prop["sustain"],
        "pathLead": 1 if route_mask == 1 else 0,
        "pathRhythm": 1 if route_mask == 2 else 0,
        "pathBass": 1 if route_mask == 4 else 0,
        "routeMask": route_mask,
    }


def _is_power_chord(song, note) -> bool:
    if not (note.mask & DOUBLE_STOP):
        return False
    frets = song.chordTemplates[note.chordId].frets
    played = [f for f in frets if f >= 0]
    if len(played) != 2:
        return False
    s1 = next(i for i, f in enumerate(frets) if f >= 0)
    s2 = next(i for i in range(len(frets) - 1, -1, -1) if frets[i] >= 0)
    return s1 <= 2 and s1 + 1 == s2 and played[0] + 2 == played[1]


def _is_drop_d_power(song, note) -> bool:
    if not (note.mask & CHORD):
        return False
    tuning = song.metadata.tuning
    if not (tuning[0] == tuning[1] - 2 and tuning[0] == tuning[2] - 2):
        return False
    frets = song.chordTemplates[note.chordId].frets
    return frets[0] != -1 and frets[0] == frets[1] == frets[2]


def _is_chord_note(note) -> bool:
    return note.mask & (CHORD | SUSTAIN | DOUBLE_STOP) == CHORD


def _is_barre(song, note) -> bool:
    if note.mask & (CHORD | DOUBLE_STOP) != CHORD:
        return False
    fingers = song.chordTemplates[note.chordId].fingers
    for f in set(fingers):
        if f != -1 and fingers.count(f) >= 3:
            return True
    return False


def _is_oblique_bend(song, note) -> bool:
    if not (note.mask & CHORD_NOTES):
        return False
    cn = song.chordNotes[note.chordNoteId]
    return sum(1 for b in cn.bends if b.count > 0) == 1


def _is_compound_bend(note) -> bool:
    bends = note.bends
    return (note.mask & BEND and len(bends) >= 3
            and bends[0].step != bends[1].step
            and bends[1].step != bends[2].step)


def _is_pre_bend(note) -> bool:
    return bool(note.mask & BEND) and note.bends and \
        note.bends[0].time == note.time and note.bends[0].step > 0


def _chord_note_mask_has(song, note, flag) -> bool:
    cn = song.chordNotes[note.chordNoteId]
    return any((m & flag) != 0 for m in cn.mask)


def _chord_note_slide_any(song, note) -> bool:
    return any(s != -1 for s in song.chordNotes[note.chordNoteId].slideTo)


def _chord_note_bends_used(song, note) -> bool:
    cn = song.chordNotes[note.chordNoteId]
    return any(b.count > 0 for b in cn.bends)


def _double_stop_strings(song, note):
    frets = song.chordTemplates[note.chordId].frets
    s1 = next(i for i, f in enumerate(frets) if f >= 0)
    s2 = next(i for i in range(len(frets) - 1, -1, -1) if frets[i] >= 0)
    return s1, s2


def _get_techniques(song, note) -> list[int]:
    mask = note.mask
    if mask in (0, SINGLE, SINGLE | OPEN):
        return []
    is_hopo = bool(mask & (HAMMER_ON | PULL_OFF))
    is_power = _is_power_chord(song, note)
    out = []
    add = out.append
    if mask & ACCENT: add(0)
    if mask & BEND: add(1)
    if mask & FRET_HAND_MUTE: add(2)
    if mask & HAMMER_ON: add(3)
    if mask & HARMONIC: add(4)
    if mask & PINCH_HARMONIC: add(5)
    if is_hopo: add(6)
    if mask & PALM_MUTE: add(7)
    if mask & PLUCK: add(8)
    if mask & PULL_OFF: add(9)
    if mask & SLAP: add(10)
    if mask & SLIDE: add(11)
    if mask & UNPITCHED_SLIDE: add(12)
    if mask & SINGLE and mask & SUSTAIN: add(13)
    if mask & TAP: add(14)
    if mask & TREMOLO: add(15)
    if mask & VIBRATO: add(16)
    if mask & (PALM_MUTE | ACCENT) == (PALM_MUTE | ACCENT): add(17)
    if mask & (PALM_MUTE | HARMONIC) == (PALM_MUTE | HARMONIC): add(18)
    if mask & (PALM_MUTE | HAMMER_ON) == (PALM_MUTE | HAMMER_ON): add(19)
    if mask & (PALM_MUTE | PULL_OFF) == (PALM_MUTE | PULL_OFF): add(20)
    if mask & (FRET_HAND_MUTE | ACCENT) == (FRET_HAND_MUTE | ACCENT): add(21)
    if mask & (BEND | TREMOLO) == (BEND | TREMOLO): add(26)
    if mask & (TREMOLO | SLIDE) == (TREMOLO | SLIDE): add(27)
    if mask & (TREMOLO | VIBRATO) == (TREMOLO | VIBRATO): add(28)
    if _is_pre_bend(note): add(29)
    if _is_oblique_bend(song, note): add(30)
    if _is_compound_bend(note): add(31)
    ds_adjacent = False
    if mask & DOUBLE_STOP:
        s1, s2 = _double_stop_strings(song, note)
        ds_adjacent = s1 + 1 == s2
    if mask & DOUBLE_STOP and not is_power and ds_adjacent: add(33)
    if mask & DOUBLE_STOP and not is_power and not ds_adjacent: add(34)
    if is_power: add(35)
    if _is_drop_d_power(song, note): add(36)
    if _is_barre(song, note): add(37)
    if _is_chord_note(note): add(38)
    fp0 = note.fingerPrintId[0]
    fp0 = fp0 - 0x10000 if fp0 >= 0x8000 else fp0
    if is_hopo and fp0 != -1: add(40)
    cn_ds = mask & CHORD_NOTES_DOUBLE_STOP == CHORD_NOTES
    if cn_ds and _chord_note_slide_any(song, note): add(41)
    if cn_ds and _chord_note_mask_has(song, note, TREMOLO): add(42)
    if mask & CHORD_NOTES and _chord_note_mask_has(song, note, HAMMER_ON): add(43)
    if mask & CHORD_NOTES_DOUBLE_STOP and _chord_note_slide_any(song, note): add(44)
    if mask & CHORD_NOTES_DOUBLE_STOP and _chord_note_mask_has(song, note, TREMOLO): add(45)
    if mask & CHORD_NOTES_DOUBLE_STOP and _chord_note_bends_used(song, note): add(46)
    return out


def _create_technique_map(song) -> dict:
    out = {}
    pis = song.phraseIterations
    for lvl, level in enumerate(song.levels):
        diff_ids = {}
        for i in range(len(pis) - 1):
            pi = pis[i]
            ids = set()
            for note in level.notes:
                if pi.time < note.time <= pi.endTime:
                    ids.update(_get_techniques(song, note))
            if ids:
                diff_ids[str(i)] = sorted(ids)
        if diff_ids:
            out[str(lvl)] = diff_ids
    return out


def _create_chord_map(song) -> dict:
    out = {}
    pis = song.phraseIterations
    for lvl, level in enumerate(song.levels):
        diff_ids = {}
        for i, pi in enumerate(pis):
            chord_ids = set()
            for hs in level.fingerprints[0]:
                chord = song.chordTemplates[hs.chordId]
                if chord.name and not (chord.mask & CHORD_MASK_ARPEGGIO) \
                        and pi.time <= hs.startTime < pi.endTime:
                    chord_ids.add(hs.chordId)
            if chord_ids:
                diff_ids[str(i)] = sorted(chord_ids)
        if diff_ids:
            out[str(lvl)] = diff_ids
    return out


def _tone_to_dto(tone: dict) -> dict:
    return {
        "GearList": tone["GearList"],
        "ToneDescriptors": tone["ToneDescriptors"],
        "NameSeparator": tone["NameSeparator"],
        "IsCustom": True,
        "Volume": f"{float(tone['Volume']):.3f}",
        "Key": tone["Key"],
        "Name": tone["Name"],
    }


def _cents(pitch: float) -> int:
    return round(1200.0 * math.log(pitch / 440.0) / math.log(2.0))


def create(project: Project, arr: ArrangementInput) -> dict:
    """Create the manifest entry (non-header attributes) for ``arr``."""
    xml, song, prop, average_tempo, hero, tone = _load(project, arr)
    meta = project.meta
    dlc_lower = meta.dlc_key.lower()
    name = _arrangement_name(arr)
    song_length = float(song.metadata.songLength)
    counts = _note_counts(song, hero)
    diffs = _difficulties(prop, counts, song_length)
    note_counts_hard = max(1.0, float(counts["hard"]))

    attr = {
        "AlbumArt": f"urn:image:dds:album_{dlc_lower}",
        "AlbumName": meta.album,
        "AlbumNameSort": meta.album_sort or meta.album,
        "ArrangementName": "Bass" if arr.route_mask == 4 else "Lead",
        "ArrangementProperties": _convert_arrangement_properties(prop, arr),
        "ArrangementSort": 0,
        "ArrangementType": 3 if arr.route_mask == 4 else 0,
        "ArtistName": meta.artist,
        "ArtistNameSort": meta.artist_sort or meta.artist,
        "BlockAsset": f"urn:emergent-world:{dlc_lower}",
        "CentOffset": _cents(arr.tuning_pitch),
        "Chords": _create_chord_map(song),
        "ChordTemplates": [
            {
                "ChordId": cid,
                "ChordName": c.name,
                "Fingers": list(c.fingers),
                "Frets": list(c.frets),
            }
            for cid, c in enumerate(song.chordTemplates)
            if c.name and not (c.mask & CHORD_MASK_ARPEGGIO)
        ],
        "DLC": True,
        "DLCKey": meta.dlc_key,
        "DNA_Chords": _get_dna_time(song, DNA_CHORD),
        "DNA_Riffs": _get_dna_time(song, DNA_RIFF),
        "DNA_Solo": _get_dna_time(song, DNA_SOLO),
        "DynamicVisualDensity": _dynamic_visual_density(len(song.levels), arr.scroll_speed),
        "EasyMastery": round(counts["easy"] / note_counts_hard, 9),
        "FullName": f"{meta.dlc_key}_{'Bass' if arr.route_mask == 4 else 'Lead'}",
        "LastConversionDateTime": "",  # volatile (D-020); blanked like the oracles
        "LeaderboardChallengeRating": 0,
        "ManifestUrn": f"urn:database:json-db:{dlc_lower}_{name}",
        "MasterID_PS3": -1,
        "MasterID_RDV": arr.master_id,
        "MasterID_XBox360": -1,
        "MaxPhraseDifficulty": len(song.levels) - 1,
        "MediumMastery": round(counts["medium"] / note_counts_hard, 9),
        "NotesEasy": counts["easy"],
        "NotesHard": counts["hard"],
        "NotesMedium": counts["medium"],
        "PersistentID": arr.persistent_id.replace("-", "").upper(),
        "PhraseIterations": [
            {
                "PhraseIndex": pi.phraseId,
                "MaxDifficulty": song.phrases[pi.phraseId].maxDifficulty,
                "Name": song.phrases[pi.phraseId].name,
                "StartTime": float(pi.time),
                "EndTime": float(pi.endTime),
            }
            for pi in song.phraseIterations
        ],
        "Phrases": [
            {
                "MaxDifficulty": int(p.maxDifficulty),
                "Name": p.name,
                "IterationCount": p.phraseIterationLinks,
            }
            for p in song.phrases
        ],
        "PreviewBankPath": f"song_{dlc_lower}_preview.bnk",
        "RelativeDifficulty": 0,
        "Score_MaxNotes": counts["hard"],
        "Score_PNV": 100000.0 / max(1.0, float(counts["hard"])),
        "Sections": [
            {
                "Name": sec.name,
                "UIName": _SECTION_UI_NAMES[sec.name.lower()],
                "Number": sec.number,
                "StartTime": float(sec.startTime),
                "EndTime": float(sec.endTime),
                "StartPhraseIterationIndex": sec.startPhraseIterationId,
                "EndPhraseIterationIndex": sec.endPhraseIterationId,
                "IsSolo": sec.name.lower().startswith("solo"),
            }
            for sec in song.sections
        ],
        "Shipping": True,
        "ShowlightsXML": f"urn:application:xml:{dlc_lower}_showlights",
        "SKU": "RS2",
        "SongAsset": f"urn:application:musicgame-song:{dlc_lower}_{name}",
        "SongAverageTempo": average_tempo if average_tempo > 0 else 120.0,
        "SongBank": f"song_{dlc_lower}.bnk",
        "SongDiffEasy": diffs["easy"],
        "SongDiffHard": diffs["hard"],
        "SongDifficulty": diffs["hard"],
        "SongDiffMed": diffs["medium"],
        "SongEvent": f"Play_{meta.dlc_key}",
        "SongKey": meta.dlc_key,
        "SongLength": song_length,
        "SongName": meta.title,
        "SongNameSort": meta.title_sort or meta.title,
        "SongOffset": -float(song.metadata.startTime),
        "SongPartition": 1,
        "SongXml": f"urn:application:xml:{dlc_lower}_{name}",
        "SongYear": meta.year,
        "TargetScore": 100000,
        "Techniques": _create_technique_map(song),
        "Tone_A": "",
        "Tone_B": "",
        "Tone_Base": tone["Key"],
        "Tone_C": "",
        "Tone_D": "",
        "Tone_Multiplayer": "",
        "Tones": [_tone_to_dto(tone)],
        "Tuning": {f"string{i}": int(v) for i, v in enumerate(song.metadata.tuning)},
    }
    if song.metadata.capo > 0:
        attr["CapoFret"] = float(song.metadata.capo)
    if arr.bass_picked:
        attr["BassPick"] = 1

    pid = attr["PersistentID"]
    return {
        "Entries": {pid: {"Attributes": attr}},
        "ModelName": "RSEnumerable_Song",
        "IterationVersion": 2,
        "InsertRoot": "Static.Songs.Entries",
    }
