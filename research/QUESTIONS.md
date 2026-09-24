# Question tree (status after round 1)

- Q1 Packaging
  - Q1.1 Which library builds RS2014 PC packages headlessly? → v2: Rocksmith2014.NET (.NET). v3: vendored 0x0L/rocksmith + Python ports (C-022, C-023, C-027) ✅
  - Q1.2 Exact PSARC entry list for a PC song (C-002) ✅ S5
  - Q1.3 Exact instrumental XML schema (C-008) ✅ S9
  - Q1.4 Can packaging be done without .NET? ✅ byte layer verified (S5/S6); asset generators ⏳ S-021/S-022 (oracle-tested)
  - Q1.5 Does the game accept flat-DD, Python-built packages? ⏳ G-002 (C-028)
- Q2 Audio
  - Q2.1 Any open-source WEM encoder? → none known; Wwise required (A-010, C-015) ✅ pending human acceptance
  - Q2.2 Does Wwise conversion work under Wine on Linux? ⏳ S-023 (D-015 fallback)
- Q3 Transcription
  - Q3.1 Installable, pinned environment → Py 3.11 lock (C-011, C-012) ✅
  - Q3.2 Accuracy on real guitar/bass (unknown outcome) ⏳ S-010 → G-001
  - Q3.3 Bass octave errors (C-006) ✅ observed; mitigation D-007
- Q4 Arrangement
  - Q4.1 Beat grid from audio → raw beat_track insufficient (C-017 refuted); strategy D (C-031) ✅ S10
  - Q4.2 Fret mapping algorithm (C-007) ✅ design, ⏳ tests
  - Q4.3 Phrases/sections/DD generation reuse (C-003) ✅ design
- Q5 Evaluation data licences, splits, known errors (C-020, C-021, C-032) ✅ S8
