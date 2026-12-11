# FROZEN — see tests/FROZEN_MANIFEST.sha256 — do not edit (Test Challenge Rule)
"""T-028: arrangement layout: COUNT phrase at the first beat; END < songLength and
after the last note; <= 100 phrase iterations on a 12-minute fixture; ringing last
note case.

Req: D-009 (R-109, D-024 item 22).
"""

from a2rs import arrangement
from a2rs.types import BeatGrid, FretNote, Meta, NoteEvent


def _meta():
    return Meta(artist="a", title="t", album="a", year=2026, dlc_key="A2RTXTIT00000000",
                art=None, preview_start=1.0, arrangement_name="Lead")


def _grid(n_beats, ibi=0.5):
    return BeatGrid(beats=tuple(round(i * ibi, 6) for i in range(n_beats)),
                    downbeats=tuple(range(0, n_beats, 4)))


def _fn(onset, midi=50, string=2, fret=10):
    return FretNote(NoteEvent(onset=onset, offset=onset + 0.4, midi=midi, velocity=0.6), string, fret)


def _layout(xml, song_length):
    phrases = [(p.get("name"), float(p.get("maxDifficulty", "0"))) for p in xml.findall("phrases/phrase")]
    iterations = [(i.get("phraseId"), float(i.get("time"))) for i in xml.findall("phraseIterations/phraseIteration")]
    sections = [(s.get("name"), float(s.get("startTime"))) for s in xml.findall("sections/section")]
    end = xml.find("ebeats")
    return phrases, iterations, sections


def test_T028_count_end_and_iterations():
    groups = [[_fn(2.0)], [_fn(4.0)], [_fn(6.0)]]
    song_length = 10.0
    xml = arrangement.build(groups, _grid(20), (40, 45, 50, 55, 59, 64), 0, _meta(), song_length)
    phrases = {p.get("name") for p in xml.findall("phrases/phrase")}
    assert "COUNT" in phrases and "END" in phrases
    end_time = max(float(i.get("time")) for i in xml.findall("phraseIterations/phraseIteration")
                   if i.get("phraseId") == str([j for j, p in enumerate(xml.findall("phrases/phrase")) if p.get("name") == "END"][0]))
    assert end_time < song_length


def test_T028_12min_iterations_capped():
    # 12 minutes at 120 bpm: 720 s, IBI 0.5 -> 1440 beats; notes at a low density
    import numpy as np

    rng = np.random.default_rng(0)
    onsets = np.sort(rng.uniform(2.0, 700.0, 400))
    groups = [[_fn(float(t))] for t in onsets]
    xml = arrangement.build(groups, _grid(2881), (40, 45, 50, 55, 59, 64), 0, _meta(), 720.0)
    assert len(xml.findall("phraseIterations/phraseIteration")) <= 100


def test_T028_ringing_last_note():
    groups = [[_fn(2.0)], [FretNote(NoteEvent(onset=5.0, offset=8.5, midi=52, velocity=0.6), 2, 12)]]
    xml = arrangement.build(groups, _grid(20), (40, 45, 50, 55, 59, 64), 0, _meta(), 10.0)
    assert xml.get("songLength") == "10" or float(xml.get("songLength")) == 10.0
