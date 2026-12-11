# FROZEN — see tests/FROZEN_MANIFEST.sha256 — do not edit (Test Challenge Rule)
"""Generate the four hand-built oracle arrangement XMLs (D-020 cases, seed 0).

Cases:
- flat_guitar  — SNG + package oracle: chords, handShapes, bends, slides, hopo,
                 one anchor of width 5; fixed point of PackageBuilder.setupInstrumental.
- flat_bass    — 4-string bass variant.
- flat_capo2   — guitar with capo 2.
- fix_ms       — SNG-only: 4+-decimal times (D-023 item 9).

All cases: song version 8, one level (flat DD), >= 4 phrase iterations with an
anchor at each iteration start, frets <= 22 or ignore, equal chord-note
sustains, clean phrase names. Deterministic (seed 0, no RNG used).

Output: tests/oracle/xml/<case>.xml (the four generated XMLs; upstream
fixtures are fetched separately into tests/fixtures/rsnet/, D-029 item 4).
"""

from __future__ import annotations

import sys
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "oracle" / "xml"

BPM = 120.0
BEAT = 60.0 / BPM  # 0.5 s
SONG_LEN = 40.0
START_BEAT = 0.0
# phrase iterations (time, phrase name); COUNT/END have maxDifficulty 0
PHRASES = [
    ("COUNT", 0.0),
    ("p1", 2.0),
    ("p2", 10.0),
    ("p3", 18.0),
    ("p4", 26.0),
    ("END", 34.0),
]
SECTIONS = [("riff", 1, 2.0), ("riff", 2, 18.0)]


def fmt(t: float, decimals: int = 3) -> str:
    return f"{t:.{decimals}f}"


def header(case: str, arrangement: str, part: int, tuning: list[int], capo: int,
           song_len: float, path_lead: int, path_bass: int) -> list[str]:
    props = (
        'represent="1" bonusArr="0" standardTuning="1" nonStandardChords="1" '
        'barreChords="1" powerChords="1" dropDPower="0" openChords="1" '
        'fingerPicking="0" pickDirection="0" doubleStops="1" palmMutes="1" '
        'harmonics="0" pinchHarmonics="0" hopo="1" tremolo="0" slides="1" '
        'unpitchedSlides="0" bends="1" tapping="0" vibrato="1" fretHandMutes="0" '
        'slapPop="0" twoFingerPicking="0" fifthsAndOctaves="0" syncopation="0" '
        'bassPick="0" sustain="1" pathLead="%d" pathRhythm="0" pathBass="%d"'
        % (path_lead, path_bass)
    )
    tuning_s = " ".join(f'string{i}="{v}"' for i, v in enumerate(tuning))
    return [
        '<?xml version="1.0" encoding="utf-8"?>',
        f'<song version="8">',
        f"  <title>a2rs oracle {case}</title>",
        f"  <arrangement>{arrangement}</arrangement>",
        f"  <part>{part}</part>",
        '  <offset>0.000</offset>',
        '  <centOffset>0</centOffset>',
        f"  <songLength>{fmt(song_len)}</songLength>",
        f"  <startBeat>{fmt(START_BEAT)}</startBeat>",
        f"  <averageTempo>{BPM:.3f}</averageTempo>",
        f"  <tuning {tuning_s} />",
        f"  <capo>{capo}</capo>",
        "  <artistName>a2rs</artistName>",
        "  <artistNameSort>a2rs</artistNameSort>",
        "  <albumName>a2rs oracle</albumName>",
        "  <albumNameSort>a2rs oracle</albumNameSort>",
        "  <albumYear>2026</albumYear>",
        '  <crowdSpeed>1</crowdSpeed>',
        f"  <arrangementProperties {props} />",
        "  <lastConversionDateTime>1-1-26 0:00</lastConversionDateTime>",
    ]


def phrases_block() -> list[str]:
    lines = ['  <phrases count="%d">' % len(PHRASES)]
    for name, _ in PHRASES:
        # Single-level flat cases: maxDifficulty must index into <levels>,
        # so it is 0 for every phrase (the real toolchain's ShowLightGenerator
        # reads Levels[phrase.MaxDifficulty]; heroLevels below are iteration
        # metadata and may name difficulties the level set does not contain).
        md = 0
        lines.append(f'    <phrase maxDifficulty="{md}" name="{name}" />')
    lines.append("  </phrases>")
    return lines


def phrase_iterations() -> list[str]:
    lines = ['  <phraseIterations count="%d">' % len(PHRASES)]
    for i, (name, t) in enumerate(PHRASES):
        if name in ("COUNT", "END"):
            lines.append(f'    <phraseIteration time="{fmt(t)}" phraseId="{i}" />')
        else:
            lines.append(f'    <phraseIteration time="{fmt(t)}" phraseId="{i}">')
            lines.append('      <heroLevels count="3">')
            lines.append('        <heroLevel hero="1" difficulty="2" />')
            lines.append('        <heroLevel hero="2" difficulty="7" />')
            lines.append('        <heroLevel hero="3" difficulty="11" />')
            lines.append("      </heroLevels>")
            lines.append("    </phraseIteration>")
    lines.append("  </phraseIterations>")
    return lines


def ebeats(song_len: float, decimals: int = 3) -> list[str]:
    n = int(round(song_len / BEAT)) + 1
    lines = ['  <ebeats count="%d">' % n]
    for i in range(n):
        t = i * BEAT
        if i % 4 == 0:
            lines.append(f'    <ebeat time="{fmt(t, decimals)}" measure="{i // 4 + 1}" />')
        else:
            lines.append(f'    <ebeat time="{fmt(t, decimals)}" />')
    lines.append("  </ebeats>")
    return lines


def sections(song_len: float) -> list[str]:
    lines = ['  <sections count="%d">' % len(SECTIONS)]
    for name, num, t in SECTIONS:
        lines.append(f'    <section name="{name}" number="{num}" startTime="{fmt(t)}" />')
    lines.append("  </sections>")
    lines.append('  <events count="4">')
    lines.append(f'    <event time="{fmt(0.0)}" code="dna_none" />')
    lines.append(f'    <event time="{fmt(2.0)}" code="E3" />')
    lines.append(f'    <event time="{fmt(2.0)}" code="dna_riff" />')
    lines.append(f'    <event time="{fmt(song_len)}" code="E13" />')
    lines.append("  </events>")
    return lines


def chord_templates(templates: list[dict]) -> list[str]:
    lines = ['  <chordTemplates count="%d">' % len(templates)]
    for t in templates:
        attrs = [f'chordName="{t["name"]}"', f'displayName="{t["display"]}"']
        for s, (fret, finger) in enumerate(zip(t["frets"], t["fingers"])):
            if fret is not None:
                attrs.append(f'fret{s}="{fret}"')
                if finger is not None:
                    attrs.append(f'finger{s}="{finger}"')
        lines.append("    <chordTemplate " + " ".join(attrs) + " />")
    lines.append("  </chordTemplates>")
    return lines


def level(notes: list[str], chords: list[str], anchors: list[str],
          handshapes: list[str]) -> list[str]:
    def block(tag: str, items: list[str]) -> list[str]:
        out = [f'    <{tag} count="{len(items)}">']
        out += ["      " + i for i in items]
        out.append(f"    </{tag}>")
        return out

    lines = ['  <levels count="1">', '    <level difficulty="0">']
    lines += block("notes", notes)
    lines += block("chords", chords)
    lines += block("anchors", anchors)
    lines += block("handShapes", handshapes)
    lines.append("    </level>")
    lines.append("  </levels>")
    return lines


def note(time: float, string: int, fret: int, decimals: int = 3,
         tag: str = "note", **attrs) -> str:
    a = [f'time="{fmt(time, decimals)}"', f'string="{string}"', f'fret="{fret}"']
    a += [f'{k}="{v}"' for k, v in attrs.items()]
    return f"<{tag} " + " ".join(a) + " />"


def chord(time: float, chord_id: int, sustain: float, decimals: int = 3,
          chord_notes: list[str] | None = None, **attrs) -> list[str]:
    # The RS vocabulary has no chord-level sustain attribute; equal chord-note
    # sustains express it (D-020 fixed-point criterion).
    a = [f'time="{fmt(time, decimals)}"', f'chordId="{chord_id}"']
    a += [f'{k}="{v}"' for k, v in attrs.items()]
    if chord_notes is not None:
        chord_notes = [n.replace("<note ", "<chordNote ").replace(" />", f' sustain="{fmt(sustain, decimals)}" />')
                       if "sustain=" not in n else n.replace("<note ", "<chordNote ")
                       for n in chord_notes]
    if not chord_notes:
        return ["<chord " + " ".join(a) + " />"]
    lines = ["<chord " + " ".join(a) + ">"]
    lines += ["  " + n for n in chord_notes]
    lines.append("</chord>")
    return lines


def build_flat_guitar() -> str:
    capo = 0
    E = {"name": "E", "display": "E", "frets": [0, 2, 2, 1, 0, 0],
         "fingers": [None, 2, 3, 1, None, None]}
    A5 = {"name": "A5", "display": "A5", "frets": [None, 0, 2, 2, None, None],
          "fingers": [None, None, 1, 1, None, None]}
    D = {"name": "D", "display": "D", "frets": [None, None, 0, 2, 3, 2],
         "fingers": [None, None, None, 1, 2, 3]}
    templates = [E, A5, D]

    notes = [
        note(2.0, 1, 0, palmMute=1),
        note(2.5, 2, 2, sustain=0.5, leftHand=2),
        note(3.0, 0, 0, mute=1),
        note(4.0, 2, 5, accent=1, leftHand=2),
        note(4.5, 2, 7, hammerOn=1, sustain=0.5),
        note(5.0, 3, 4, slideTo=6, sustain=1.0),
        note(6.0, 2, 9, bend=1, sustain=1.0),  # replaced by bendValues below
        note(7.0, 1, 7, pullOff=1, sustain=0.5),
        note(8.0, 0, 12, harmonic=1),
        note(8.5, 2, 10, vibrato=1, sustain=1.0),
        note(26.0, 5, 22, leftHand=1),
        note(26.5, 4, 20, sustain=0.5),
        note(33.5, 0, 0, mute=1),
    ]
    # the bend note needs nested bendValues; rebuild it properly
    notes[6] = ('<note time="6.000" string="2" fret="9" bend="1" sustain="1.000">\n'
                '          <bendValues count="2">\n'
                '            <bendValue time="6.000" step="0.000" />\n'
                '            <bendValue time="6.500" step="1.000" />\n'
                "          </bendValues>\n"
                "        </note>")

    chords: list[str] = []
    # E major chord at 10.0: chordNotes mirror the template, equal sustains
    e_notes = [
        note(10.0, 0, 0), note(10.0, 1, 2, leftHand=2),
        note(10.0, 2, 2, leftHand=3), note(10.0, 3, 1, leftHand=1),
        note(10.0, 4, 0), note(10.0, 5, 0),
    ]
    for i, c in enumerate(chord(10.0, 0, 1.0, palmMute=1, chord_notes=e_notes)):
        chords.append(c if i == 0 else c)
    a5_notes = [note(18.0, 1, 0), note(18.0, 2, 2, leftHand=1),
                note(18.0, 3, 2, leftHand=1)]
    chords += chord(18.0, 1, 1.5, accent=1, chord_notes=a5_notes)
    d_notes = [note(22.0, 2, 0), note(22.0, 3, 2, leftHand=1),
               note(22.0, 4, 3, leftHand=2), note(22.0, 5, 2, leftHand=3)]
    chords += chord(22.0, 2, 1.0, chord_notes=d_notes)
    chords += chord(30.0, 1, 0.5)

    anchors = [
        '<anchor time="2.000" fret="2" width="5.000" />',
        '<anchor time="10.000" fret="0" width="4.000" />',
        '<anchor time="18.000" fret="0" width="4.000" />',
        '<anchor time="26.000" fret="20" width="4.000" />',
        '<anchor time="34.000" fret="0" width="4.000" />',
    ]
    handshapes = [
        '<handShape chordId="0" startTime="10.000" endTime="11.000" />',
        '<handShape chordId="1" startTime="18.000" endTime="19.500" />',
        '<handShape chordId="2" startTime="22.000" endTime="23.000" />',
    ]

    lines = header("flat_guitar", "Lead", 1, [0, 0, 0, 0, 0, 0], capo,
                   SONG_LEN, 1, 0)
    lines += phrases_block() + phrase_iterations()
    lines += ['  <newLinkedDiffs count="0" />', '  <linkedDiffs count="0" />',
              '  <phraseProperties count="0" />']
    lines += chord_templates(templates)
    lines += ebeats(SONG_LEN) + sections(SONG_LEN)
    lines += level(notes, chords, anchors, handshapes)
    lines.append("  <tonebase>guitar</tonebase>")
    lines.append("</song>")
    return "\n".join(lines) + "\n"


def build_flat_bass() -> str:
    # standard bass tuning: all -2 (RS convention)
    notes = [
        note(2.0, 1, 0, palmMute=1),
        note(2.5, 2, 3, sustain=0.5, leftHand=2),
        note(4.0, 1, 5, accent=1),
        note(4.5, 1, 7, hammerOn=1, sustain=0.5),
        note(6.0, 3, 4, slideTo=6, sustain=1.0),
        note(8.0, 0, 0, mute=1),
        note(26.0, 3, 19, leftHand=1),
        note(33.5, 0, 0, mute=1),
    ]
    chords: list[str] = []
    anchors = [
        '<anchor time="2.000" fret="2" width="4.000" />',
        '<anchor time="10.000" fret="3" width="4.000" />',
        '<anchor time="18.000" fret="0" width="4.000" />',
        '<anchor time="26.000" fret="19" width="4.000" />',
        '<anchor time="34.000" fret="0" width="4.000" />',
    ]
    handshapes: list[str] = []
    lines = header("flat_bass", "Bass", 1, [-2, -2, -2, -2, -2, -2], 0,
                   SONG_LEN, 0, 1)
    lines += phrases_block() + phrase_iterations()
    lines += ['  <newLinkedDiffs count="0" />', '  <linkedDiffs count="0" />',
              '  <phraseProperties count="0" />']
    lines += chord_templates([])
    lines += ebeats(SONG_LEN) + sections(SONG_LEN)
    lines += level(notes, chords, anchors, handshapes)
    lines.append("  <tonebase>bass</tonebase>")
    lines.append("</song>")
    return "\n".join(lines) + "\n"


def build_flat_capo2() -> str:
    capo = 2
    G = {"name": "G", "display": "G", "frets": [3, 2, 0, 0, 0, 3],
         "fingers": [2, 1, None, None, None, 3]}
    templates = [G]
    notes = [
        note(2.0, 0, 3, leftHand=2, sustain=0.5),
        note(2.5, 1, 2, leftHand=1),
        note(4.0, 5, 3, leftHand=3, sustain=1.0),
        note(6.0, 3, 0),
        note(8.0, 2, 0, mute=1),
        note(26.0, 4, 12, sustain=0.5),
        note(33.5, 0, 3, mute=1),
    ]
    g_notes = [note(10.0, 0, 3, leftHand=2), note(10.0, 1, 2, leftHand=1),
               note(10.0, 2, 0), note(10.0, 3, 0), note(10.0, 4, 0),
               note(10.0, 5, 3, leftHand=3)]
    chords = chord(10.0, 0, 1.0, chord_notes=g_notes)
    anchors = [
        '<anchor time="2.000" fret="0" width="4.000" />',
        '<anchor time="10.000" fret="0" width="4.000" />',
        '<anchor time="18.000" fret="2" width="4.000" />',
        '<anchor time="26.000" fret="10" width="4.000" />',
        '<anchor time="34.000" fret="0" width="4.000" />',
    ]
    handshapes = ['<handShape chordId="0" startTime="10.000" endTime="11.000" />']
    lines = header("flat_capo2", "Lead", 1, [0, 0, 0, 0, 0, 0], capo,
                   SONG_LEN, 1, 0)
    lines += phrases_block() + phrase_iterations()
    lines += ['  <newLinkedDiffs count="0" />', '  <linkedDiffs count="0" />',
              '  <phraseProperties count="0" />']
    lines += chord_templates(templates)
    lines += ebeats(SONG_LEN) + sections(SONG_LEN)
    lines += level(notes, chords, anchors, handshapes)
    lines.append("  <tonebase>guitar</tonebase>")
    lines.append("</song>")
    return "\n".join(lines) + "\n"


def build_fix_ms() -> str:
    """SNG-only case with 4+-decimal times (D-023 item 9)."""
    notes = [
        note(2.0, 1, 0, decimals=4, palmMute=1),
        note(2.5, 2, 2, decimals=4, sustain=0.4375, leftHand=2),
        note(4.1234, 0, 1, decimals=4, accent=1),
        note(4.625, 2, 5, decimals=4, sustain=0.5),
        note(6.25, 3, 4, decimals=4, slideTo=6, sustain=0.75),
        note(8.0, 1, 7, decimals=4, hammerOn=1, sustain=0.5),
        note(10.5, 0, 0, decimals=4, mute=1),
        note(18.75, 2, 7, decimals=4, pullOff=1, sustain=0.25),
        note(26.0, 4, 15, decimals=4, sustain=0.5),
        note(33.5, 0, 0, decimals=4, mute=1),
    ]
    anchors = [
        '<anchor time="2.0000" fret="2" width="4.000" />',
        '<anchor time="10.000" fret="0" width="4.000" />',
        '<anchor time="18.000" fret="5" width="4.000" />',
        '<anchor time="26.000" fret="15" width="4.000" />',
        '<anchor time="34.000" fret="0" width="4.000" />',
    ]
    lines = header("fix_ms", "Lead", 1, [0, 0, 0, 0, 0, 0], 0, SONG_LEN, 1, 0)
    lines += phrases_block() + phrase_iterations()
    lines += ['  <newLinkedDiffs count="0" />', '  <linkedDiffs count="0" />',
              '  <phraseProperties count="0" />']
    lines += chord_templates([])
    lines += ebeats(SONG_LEN) + sections(SONG_LEN)
    lines += level(notes, [], anchors, [])
    lines.append("  <tonebase>guitar</tonebase>")
    lines.append("</song>")
    return "\n".join(lines) + "\n"


CASES = {
    "flat_guitar": build_flat_guitar,
    "flat_bass": build_flat_bass,
    "flat_capo2": build_flat_capo2,
    "fix_ms": build_fix_ms,
}


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    for name, fn in CASES.items():
        text = fn()
        (OUT / f"{name}.xml").write_text(text, encoding="utf-8")
        print(f"wrote {OUT / (name + '.xml')} ({len(text)} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
