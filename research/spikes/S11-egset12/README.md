# S11 — EGSet12 as clean guitar held-out set (2026-12-03)

Question: is there a guitar note dataset that basic-pitch 0.4.0 was not trained on, usable under a licence that
allows evaluation use, with note-level labels?

Candidates checked (sources: SRC-EGSET12, SRC-BP-PAPER, SRC-EGDB, SRC-GAPS, SRC-IDMT in research/SOURCES.md):
| Dataset | In basic-pitch training? | Licence | Note labels | Verdict |
|---|---|---|---|---|
| GuitarSet | **Yes** (648/720 tracks, split random by track) | CC BY 4.0 | per-string notes | upper bound only |
| **EGSet12** (Zenodo 11406378, 2024) | No (published after basic-pitch; not in its Table 1) | **CC BY 4.0** | per-string `note_midi` (onset+duration), JAMS | **chosen** |
| EGDB (Chen et al. 2022) | No | **none stated** (Google Drive) | pitch+onset, offsets estimated | not usable until authors state a licence; optional |
| GAPS (2024) | n/a (nylon classical) | audio on YouTube, licence unclear | onset only | rejected |
| IDMT-SMT-Guitar | No | CC BY-NC-ND 4.0 | mostly isolated notes/chords, no per-note onset/offset in pieces | rejected |

Verified by download (3 of 12 files hashed; all 12 JAMS parsed): md5 of 01/06/12 .wav and .jams equal the Zenodo API
checksums. 48 kHz stereo (duplicated channels), 24-36 s each. JAMS holds six `note_midi` annotations (one per string)
with `time`, `duration`, `value`; plus `pitch_contour` and `tempo` (BPM, e.g. 80). 12 pieces, 1567 notes in total,
Telecaster through a Yamaha B15 amp, ECM8000 mic at 15 cm (so not a DI stem: harder than a clean stem).
Limitations: only ~6 minutes and 1567 notes, one player, one guitar -> wide confidence intervals; electric guitar
only (bass remains Slakh).
Remaining checks (S-010 step, before use): md5 of all 12 wavs; confirm the string-index to MIDI mapping and that
onset times agree with audio (GuitarSet had two mis-timed excerpts, so every piece is checked with an onset-envelope
cross-correlation; |offset| > 50 ms → piece excluded and recorded).
