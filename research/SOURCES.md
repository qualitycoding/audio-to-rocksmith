# Sources

| Key | Source | Tier | Verification note |
|---|---|---|---|
| SRC-RSNET | github.com/iminashi/Rocksmith2014.NET @ b87c9a3afd31c40ade9685a9244e718e7581c0cb (2026-03-13) | 1 (source) | Cloned and inspected, spike S2 |
| SRC-BP | pypi.org/project/basic-pitch 0.4.0 (uploaded 2024-08-16), requires_dist metadata | 1 | Installed and executed on Python 3.11.16, spike S3 |
| SRC-PYPI | PyPI JSON API for librosa, mir_eval, numpy, scipy, pretty_midi, soundfile, madmom | 1 | Queried 2026-09-23 |
| SRC-DLCB | cfmanager.customsforge.com/tools/DLCBuilder (DLC Builder v3.5.0) | 3 | Read 2026-09-23 |
| SRC-RSTK | github.com/rscustom/rocksmith-custom-song-toolkit releases (latest tag seen 2.9.0.0) | 2 | Read 2026-09-23; used only to reject RSTK |
| SRC-CF66838 | customsforge.com topic 66838 (RSTK needs Wwise 2013) | 4 | Single forum source; not load-bearing |
| SRC-MIREVAL | mir_eval 0.8.2 transcription module | 1 | Executed in S3 |

Note: madmom 0.16.1 was considered for beat tracking and rejected: its model files are CC BY-NC-SA (PyPI licence field) and its last release predates Python 3.11.
| SRC-PYRS | github.com/0x0L/rocksmith @ d21b70b926fca00c7da1409e4ccd488fefac247d (MIT) | 1 (source) | Executed against real fixtures, spike S5 |
| SRC-PSARCJS | npm psarcjs 1.3.2 (sandiz) | 1 (source) | Executed as independent reader, spike S6 |
| SRC-RSNET-TESTS | Rocksmith2014.NET @ b87c9a3 `tests/` fixtures (MIT) | 1 | Hashed in S5 oracle list |
| SRC-PILLOW | Pillow 12.3.0 DDS plugin | 1 | DXT1/DXT5 write+read test 2026-09-24 |
| SRC-GUITARSET | zenodo.org/records/3371780 (GuitarSet v1.1.0, CC BY 4.0) | 1 | Record page read 2026-09-24; mirdata 1.1.0 index counted |
| SRC-GS-ISSUE5 | github.com/marl/GuitarSet/issues/5 | 2 | Read 2026-09-24 |
| SRC-SLAKH | zenodo.org/records/4599666 (Slakh2100-redux, CC BY 4.0) | 1 | Record page read 2026-09-24 |
| SRC-SLAKH-UTILS | github.com/ethman/slakh-utils (README, splits/redux.json) | 1 | Fetched 2026-09-24 |
| SRC-RSNET-XML | Rocksmith2014.NET @ b87c9a3 src/Rocksmith2014.XML/*.cs | 1 | Writer vocabulary extracted, spike S9 |
| SRC-RSNET-INTEG | Rocksmith2014.NET @ b87c9a3 tests/Rocksmith2014.IntegrationTests (rs2dlc, PackageBuildingTests.fs, psarc/test_p.psarc) | 1 | Read 2026-09-24 |
| SRC-EGSET12 | zenodo.org/records/11406378 (EGSet12, CC BY 4.0) + Zenodo API | 1 | Read and downloaded 2026-12-03 (S11) |
| SRC-BP-PAPER | arxiv.org/abs/2203.09893 (Bittner et al. 2022) Table 1 | 1 | Read 2026-12-03 |
| SRC-EGDB | arxiv.org/pdf/2202.09907 and ss12f32v.github.io/Guitar-Transcription | 2 | Read 2026-12-03; no licence stated |
| SRC-GAPS | arxiv.org/html/2408.08653v2 | 2 | Read 2026-12-03 |
| SRC-IDMT | idmt.fraunhofer.de/en/publications/datasets/guitar.html | 2 | Read 2026-12-03 |
