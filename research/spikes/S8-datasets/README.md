# S8 — benchmark datasets (S-001 action 1), 2026-09-24

## GuitarSet (C-020 → verified)
- Zenodo record 3371780, **v1.1.0**, DOI 10.5281/zenodo.3371780, licence **CC BY 4.0** (read on the record page).
- Files used: `annotation.zip` (39.1 MB, md5 b39b78e63d3446f2e54ddb7a54df9b10) and `audio_mono-mic.zip`
  (656.9 MB, md5 275966d6610ac34999b58426beb119c3).
- 360 excerpts = 6 players (00–05) × 60; 180 comp + 180 solo (mirdata 1.1.0 index; `guitarset_index_summary.json`).
  Held-out player 05 = 60 excerpts, listed in the summary.
- **Known errors** (marl/GuitarSet issue #5, open): `04_BN3-154-E_comp` (+0.409 s) and `04_Jazz1-200-B_comp` (+0.309 s):
  every annotation shifted to the second onset. Both are player 04 → in the tuning split. D-012 excludes them.
  Issue #4 (one duplicated MIDI note) does not affect JAMS-based scoring.
- Attribution required by the licence: cite Xi et al., ISMIR 2018, and the DOI, in README and benchmark output.

## Slakh2100 (C-021 → verified)
- Zenodo record 4599666, version **Slakh2100-redux**, DOI 10.5281/zenodo.4599666, licence **CC BY 4.0**.
- One tarball, `slakh2100_flac_redux.tar.gz`, **104.3 GB** (md5 f4b71b6c45ac9b506f59788456b3f0c4). No per-split download.
- Redux split: 1 710 tracks kept, 390 moved to `omitted/` because of duplicate MIDI (211 train, 105 validation, 74 test;
  counted from slakh-utils `splits/redux.json`). Test split = 225 − 74 = **151** tracks (matches slakh-utils README).
- Every mix has ≥ 1 bass source; `metadata.yaml` per track gives `inst_class` ("Bass"), `audio_rendered`, `program_num`.
- Audio is synthetic (sample-based virtual instruments), mono 44.1 kHz FLAC → R-006 (overstates real-bass accuracy).
