# FROZEN — see tests/FROZEN_MANIFEST.sha256 — do not edit (Test Challenge Rule)
"""T-026: one hand-made XML per error code E001..E013 is rejected with that code
(E004/E013 via max_fret/capo/dlc_key arguments); the four upstream fixtures give zero
errors among E001..E009 and W004 fires on the lead fixture.

Req: D-018; Decision: D-025 item 8, D-024 item 12.
"""

from pathlib import Path
from xml.etree import ElementTree as ET

import pytest

from a2rs import validate
from tests.helpers import paths

FIXTURE_FACTS = Path(__file__).parent / "fixtures" / "generated" / "fixture_facts.json"

UPSTREAM = ["fix_instrumental", "fix_instrumental_capo", "arr_lead_RS2", "arr_bass_RS2"]


def _check(path: Path, **kwargs):
    xml = ET.parse(path).getroot()
    return validate.check(xml, **kwargs)


def test_T026_upstream_fixtures_zero_errors():
    facts = {k: v for k, v in __import__("json").loads(FIXTURE_FACTS.read_text()).items()}
    for name in UPSTREAM:
        issues = _check(paths.resolve(name), max_fret=facts[name]["max_fret"], capo=facts[name]["capo"])
        errors = [i for i in issues if i.severity == "error"]
        assert errors == [], (name, errors)


def test_T026_w004_on_lead():
    issues = _check(paths.resolve("arr_lead_RS2"))
    assert any(i.code == "W004" for i in issues)


# Hand-made per-code cases (DEV-027a, human-authorized frozen repair): each
# case starts from a clean minimal chart and mutates exactly the aspect the
# code guards, so `check` rejects it with that code. E010–E012 and E013 run in
# generated mode (dlc_key given), as does the E013 case itself; the upstream
# fixtures remain covered by the two tests above.
_BASE = """<song version="8">
  <songLength>{song_length}</songLength>
  <capo>0</capo>
  <arrangement>Lead</arrangement>
  <phrases count="3">
    <phrase maxDifficulty="0" name="COUNT"/>
    <phrase maxDifficulty="9" name="default"/>
    <phrase maxDifficulty="0" name="{end_name}"/>
  </phrases>
  <phraseIterations count="{iter_count}">
{iterations}  </phraseIterations>
  <chordTemplates count="1">
    <chordTemplate chordName="C" displayName="C" fret0="0" fret1="2" fret2="2" fret3="1" fret4="0" fret5="0"/>
  </chordTemplates>
  <ebeats count="{ebeat_count}">
{ebeats}  </ebeats>
  <sections count="1">
    <section name="riff" number="1" startTime="{sec_time}"/>
  </sections>
  <levels count="1">
    <level difficulty="0">
      <notes count="{note_count}">
{notes}      </notes>
      <chords count="1">
        <chord time="2" chordId="{chord_id}">
          <chordNote time="2" string="0" fret="0" sustain="0.5"/>
          <chordNote time="2" string="{cn_string}" fret="2" sustain="0.5"/>
        </chord>
      </chords>
      <anchors count="2">
        <anchor time="0" fret="1" width="4"/>
        <anchor time="1" fret="1" width="4"/>
      </anchors>
      <handShapes count="1">
        <handShape chordId="{chord_id}" startTime="2" endTime="3"/>
      </handShapes>
    </level>
  </levels>
</song>
"""

_DEFAULTS = dict(
    song_length="10", end_name="END",
    iter_count="3",
    iterations='    <phraseIteration time="0" phraseId="0"/>\n'
               '    <phraseIteration time="1" phraseId="1"/>\n'
               '    <phraseIteration time="9" phraseId="2"/>\n',
    ebeat_count="2", ebeats='    <ebeat time="0" measure="1"/>\n    <ebeat time="1"/>\n',
    sec_time="1", note_count="1",
    notes='    <note time="1" string="1" fret="2" sustain="0.5"/>\n',
    chord_id="0", cn_string="1",
)

_CASES: dict[str, tuple[dict[str, str], dict[str, object]]] = {
    # code -> (overrides to _BASE format values, extra validate.check kwargs)
    "E001": (dict(notes='    <note time="1" string="1" fret="9" sustain="0.5"/>\n'), {}),
    "E002": (dict(chord_id="7"), {}),
    "E003": (dict(cn_string="0"), {}),
    "E004": (dict(notes='    <note time="1" string="1" fret="23" sustain="0.5"/>\n'), {}),
    "E005": (dict(
        note_count="2",
        notes='    <note time="2" string="1" fret="2" sustain="0.5"/>\n'
              '    <note time="1" string="1" fret="2" sustain="0.5"/>\n'), {}),
    "E006": (dict(end_name="end"), {}),
    "E007": (dict(
        iterations='    <phraseIteration time="0" phraseId="0"/>\n'
                   '    <phraseIteration time="1" phraseId="9"/>\n'
                   '    <phraseIteration time="9" phraseId="2"/>\n'), {}),
    "E008": (dict(sec_time="20"), {}),
    "E009": (dict(ebeat_count="2",
                  ebeats='    <ebeat time="1" measure="1"/>\n    <ebeat time="0"/>\n'), {}),
    "E010": (dict(
        iterations='    <phraseIteration time="0" phraseId="0"/>\n'
                   '    <phraseIteration time="5" phraseId="1"/>\n'
                   '    <phraseIteration time="9" phraseId="2"/>\n'),
        dict(dlc_key="A2RTXTIT00000000")),
    "E011": (dict(notes='    <note time="12" string="1" fret="2" sustain="0.5"/>\n'),
             dict(dlc_key="A2RTXTIT00000000")),
    "E012": (dict(
        song_length="1000",
        iter_count="101",
        iterations='    <phraseIteration time="0" phraseId="0"/>\n' + "".join(
            f'    <phraseIteration time="{i}" phraseId="1"/>\n' for i in range(1, 101))),
        dict(dlc_key="A2RTXTIT00000000")),
    "E013": (dict(), dict(dlc_key="bad key!")),
}


@pytest.mark.parametrize("code", [f"E{i:03d}" for i in range(1, 14)])
def test_T026_error_codes(tmp_path: Path, code: str):
    overrides, kwargs = _CASES[code]
    values = dict(_DEFAULTS)
    values.update(overrides)
    xml = ET.fromstring(_BASE.format(**values))
    issues = validate.check(xml, max_fret=22, capo=0, **kwargs)
    codes = {i.code for i in issues if i.severity == "error"}
    assert code in codes, (code, codes)
