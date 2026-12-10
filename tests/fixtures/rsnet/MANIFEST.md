# Fetched Rocksmith2014.NET fixtures (MIT, never committed)

Fetched from `iminashi/Rocksmith2014.NET @ b87c9a3afd31c40ade9685a9244e718e7581c0cb` by `scripts/fetch_refs.sh` (S-005a).
Verify with `sha256sum -c MANIFEST.sha256` from this directory.

| logical | upstream path | sha256 | purpose |
|---|---|---|---|
| `conversion_instrumental` | `tests/Rocksmith2014.Conversion.Tests/instrumental.xml` | `c27ecf50eee1d3e9…` | T-067 SNG oracle input (fix_instrumental) |
| `conversion_instrumental_sng` | `tests/Rocksmith2014.Conversion.Tests/instrumental.sng` | `468429dc8618c94b…` | historic reference (spike evidence only) |
| `fix_instrumental` | `tests/Rocksmith2014.DLCProject.Tests/instrumental.xml` | `20c7dcf1b4c0a3b5…` | SNG oracle input; T-026 validator fixture |
| `fix_instrumental_capo` | `tests/Rocksmith2014.DLCProject.Tests/instrumental_capo.xml` | `ae30479e5cb977b4…` | SNG oracle input (capo); T-015/T-026 |
| `packed_pc` | `tests/Rocksmith2014.SNG.Tests/packed_pc.sng` | `90f603743c2e5518…` | T-065 bit-exact vendored reader check |
| `packed_mac` | `tests/Rocksmith2014.SNG.Tests/packed_mac.sng` | `e11e6c1644d00287…` | T-065 bit-exact vendored reader check |
| `unpacked_sng` | `tests/Rocksmith2014.SNG.Tests/unpacked.sng` | `10ea33fc07db7d1b…` | T-065 unpacked SNG round trip |
| `psarc_test_p` | `tests/Rocksmith2014.PSARC.Tests/test_p.psarc` | `dea18f52b25c0387…` | T-065 PSARC reader check |
| `psarc_partially_compressed` | `tests/Rocksmith2014.PSARC.Tests/partially_compressed_test_p.psarc` | `70e3c9a55b181fdd…` | T-065 PSARC reader check |
| `psarc_integration_test_p` | `tests/Rocksmith2014.IntegrationTests/psarc/test_p.psarc` | `83eebd906831d3df…` | structural-mode historic package (T-067/T-073/T-074) |
| `arr_lead_RS2` | `tests/Rocksmith2014.IntegrationTests/project/arr_lead_RS2.xml` | `b2afda61acb6eab8…` | tone source (D-009a); integration XML |
| `arr_bass_RS2` | `tests/Rocksmith2014.IntegrationTests/project/arr_bass_RS2.xml` | `434275dc1c9d58f2…` | tone source; integration XML |
| `bwv0573_wem` | `tests/Rocksmith2014.IntegrationTests/project/BWV0573.wem` | `bcbabf8a7b590180…` | S-030 BWV0573 facts (52.48 s) |
| `bwv0573_preview_wem` | `tests/Rocksmith2014.IntegrationTests/project/BWV0573_preview.wem` | `e9e88486aafe38fa…` | preview WEM fixture |
| `cover_png` | `tests/Rocksmith2014.IntegrationTests/project/cover.png` | `d5857becfe95f604…` | album art fixture (D-010) |
| `bwv0573_wave` | `tests/Rocksmith2014.Audio.Tests/BWV0573_wave.wav` | `384757fe152eab86…` | T-069 loudness; S-030 real-audio case |
| `bwv0573_wwise_wem` | `tests/Rocksmith2014.Audio.Tests/BWV0573_wwise.wem` | `91746e9cda0cdb07…` | T-025/T-069; CI WEM fixture (42.48 s, D-015) |
| `bwv0573_ogg` | `tests/Rocksmith2014.Audio.Tests/BWV0573_vorbis.ogg` | `c5c14d4ebba1a585…` | T-069 loudness ogg variant |
| `bwv0573_flac` | `tests/Rocksmith2014.Audio.Tests/BWV0573_flac.flac` | `280392174c170a8d…` | T-069 loudness flac variant |
| `test_bnk` | `tests/Rocksmith2014.DLCProject.Tests/test.bnk` | `f4d5a995edc0b05a…` | T-066 historic BNK (structural mode) |
| `test_xblock` | `tests/Rocksmith2014.DLCProject.Tests/test.xblock` | `ab2a7ffffffe60b1…` | T-073 historic xblock |
