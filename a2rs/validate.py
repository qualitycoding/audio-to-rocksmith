"""a2rs.validate — arrangement validator (D-018).

Two rule sets share one signature (D-002):

- ``dlc_key=None`` — upstream-fixture mode: E001–E009 plus warnings W001–W004
  (D-024 item 12 / D-025 item 8: the human-made fixtures are checked for
  E001–E009 only; E010–E012 describe *generated* charts).
- ``dlc_key`` given — generated-chart mode: E001–E013 all apply; E013 checks
  the DLC key against the D-010a rule (``[A-Za-z0-9]{5,30}``).

Fixture-proven boundary rules (S13, tests/fixtures/generated/fixture_facts.json):
``ignore="1"`` notes are exempt from E004; E004 bounds are ``0..max_fret``
(the upstream capo fixture carries written frets 1..capo without ``ignore``).
"""

from __future__ import annotations

import re
import xml.etree.ElementTree as ET

from .types import Issue

_DLC_KEY_RE = re.compile(r"^[A-Za-z0-9]{5,30}$")
_EPS = 1e-9


def check(xml: ET.Element, max_fret: int = 22, capo: int = 0, dlc_key: str | None = None) -> list[Issue]:
    """D-018; E004 uses max_fret/capo, E013 uses dlc_key (skipped when None)."""
    issues: list[Issue] = []

    def err(code: str, message: str, time: float | None) -> None:
        issues.append(Issue(code=code, severity="error", message=message, time=time))

    def warn(code: str, message: str, time: float | None) -> None:
        issues.append(Issue(code=code, severity="warning", message=message, time=time))

    song_length = float(xml.findtext("songLength") or 0.0)

    levels = xml.findall("levels/level")
    anchors = [
        (float(a.get("time")), int(a.get("fret")), float(a.get("width")))
        for a in xml.findall("levels/level/anchors/anchor")
    ]

    def active_anchor(t: float) -> tuple[float, int, float] | None:
        act = [a for a in anchors if a[0] <= t + _EPS]
        return act[-1] if act else None

    templates = xml.findall("chordTemplates/chordTemplate")
    phrases = xml.findall("phrases/phrase")
    iterations = xml.findall("phraseIterations/phraseIteration")

    for level in levels:
        # E001 NoteOutsideAnchor (fretted notes, upstream-tolerant: notes before
        # the first anchor are not counted — same rule as spike S13).
        for note in level.findall("notes/note"):
            fret = int(note.get("fret", "0"))
            if fret < 1:
                continue
            t = float(note.get("time", "0"))
            act = active_anchor(t)
            if act is not None and not (act[1] <= fret <= act[1] + act[2] - 1 + _EPS):
                err("E001", f"note at {t:.3f}s fret {fret} outside active anchor "
                            f"[{act[1]}..{act[1] + act[2] - 1}]", t)
        # E003 ChordStringReuse
        for chord in level.findall("chords/chord"):
            strings = [cn.get("string") for cn in chord.findall("chordNote")]
            if len(strings) != len(set(strings)):
                err("E003", f"chord at {float(chord.get('time', '0')):.3f}s reuses a string",
                    float(chord.get("time", "0")))
        # E004 FretOutOfRange (ignore="1" exempt)
        for elem in level.findall("notes/note") + level.findall("chords/chord/chordNote"):
            if elem.get("ignore") == "1":
                continue
            fret = int(elem.get("fret", "0"))
            if fret < 0 or fret > max_fret:
                err("E004", f"fret {fret} out of range 0..{max_fret}",
                    float(elem.get("time", "0")))
        # E005 TimeNotMonotonic (per container, per level)
        for container in ("notes", "chords"):
            tag = "note" if container == "notes" else "chord"
            times = [float(e.get("time", "0")) for e in level.findall(f"{container}/{tag}")]
            if any(b < a - _EPS for a, b in zip(times, times[1:])):
                err("E005", f"{tag} times not monotonic in level {level.get('difficulty')}",
                    times[1] if len(times) > 1 else None)
        # W001 SustainOverlapsNextOnString
        by_string: dict[str, list[tuple[float, float]]] = {}
        for note in level.findall("notes/note"):
            t = float(note.get("time", "0"))
            end = t + float(note.get("sustain") or 0.0)
            by_string.setdefault(note.get("string", "0"), []).append((t, end))
        for string, spans in by_string.items():
            spans.sort()
            for (t0, end0), (t1, _) in zip(spans, spans[1:]):
                if end0 > t1 + _EPS:
                    warn("W001", f"sustain on string {string} overlaps the next note", t0)

    # E002 MissingChordTemplate (chordId is the 0-based chordTemplate index)
    for chord in xml.findall("levels/level/chords/chord"):
        cid = int(chord.get("chordId", "-1"))
        if not (0 <= cid < len(templates)):
            err("E002", f"chordId {cid} has no chordTemplate",
                float(chord.get("time", "0")))

    # W002 AnchorWidthOver7
    for t, _, width in anchors:
        if width > 7:
            warn("W002", f"anchor width {width} over 7", t)

    # E006 MissingCountOrEndPhrase
    names = {p.get("name") for p in phrases}
    if "COUNT" not in names:
        err("E006", "missing COUNT phrase", None)
    if "END" not in names:
        err("E006", "missing END phrase", None)

    # E007 IterationWithoutPhrase
    for it in iterations:
        pid = int(it.get("phraseId", "-1"))
        if not (0 <= pid < len(phrases)):
            err("E007", f"phraseIteration references missing phrase {pid}",
                float(it.get("time", "0")))

    # E008 SectionOrPhraseOutsideSong
    for sec in xml.findall("sections/section"):
        t = float(sec.get("startTime", "0"))
        if t > song_length + _EPS:
            err("E008", f"section {sec.get('name')} starts after song end", t)
    for it in iterations:
        t = float(it.get("time", "0"))
        if t > song_length + _EPS:
            err("E008", "phraseIteration starts after song end", t)

    # E009 EbeatsNotIncreasing / W004 EbeatAfterSongLength / W003 NotesBeforeFirstBeat
    ebeats = [float(e.get("time", "0")) for e in xml.findall("ebeats/ebeat")]
    if any(b <= a + _EPS for a, b in zip(ebeats, ebeats[1:])):
        err("E009", "ebeats not strictly increasing", None)
    for t in ebeats:
        if t > song_length + _EPS:
            warn("W004", f"ebeat at {t:.3f}s after songLength {song_length:.3f}", t)
    if ebeats:
        first_beat = ebeats[0]
        for level in levels:
            for note in level.findall("notes/note"):
                t = float(note.get("time", "0"))
                if t < first_beat - _EPS:
                    warn("W003", f"note at {t:.3f}s before the first beat", t)

    # --- generated-chart rules (D-018: E010–E012 describe generated charts) ---
    if dlc_key is not None:
        non_count = [
            float(it.get("time", "0")) for it in iterations
            if 0 <= int(it.get("phraseId", "-1")) < len(phrases)
            and phrases[int(it.get("phraseId", "-1"))].get("name") != "COUNT"
        ]
        first_non_count = min(non_count) if non_count else None
        if first_non_count is not None:
            for level in levels:
                for elem in level.findall("notes/note") + level.findall("chords/chord"):
                    t = float(elem.get("time", "0"))
                    if t < first_non_count - _EPS:
                        err("E010", f"note at {t:.3f}s before the first non-COUNT phrase", t)
        for level in levels:
            for elem in level.findall("notes/note") + level.findall("chords/chord"):
                t = float(elem.get("time", "0"))
                if t > song_length + _EPS:
                    err("E011", f"note at {t:.3f}s after song end", t)
        if len(iterations) > 100:
            err("E012", f"{len(iterations)} phrase iterations (> 100)", None)
        if not _DLC_KEY_RE.match(dlc_key):
            err("E013", f"dlc_key {dlc_key!r} does not match [A-Za-z0-9]{{5,30}}", None)

    return issues
