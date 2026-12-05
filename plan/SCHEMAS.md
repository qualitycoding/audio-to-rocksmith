# File schemas (fixed before the freeze; CR-216)

All JSON (except files whose definition here has no `schema_version`: `e2e.json`, `env.json`, `ids.json`, `perf.json`, `t023_thresholds.json`, `fixture_facts.json`, `loudness.json`, `volatile_fields.json`, oracle JSON; D-027 item 21) is UTF-8, `indent=2`, keys sorted, `schema_version: 1`.

**Provenance object** (D-014; embedded as `provenance` in notes.json, report.json, benchmark.json):
`git_commit` (str, `"unknown"` allowed), `lock_sha256` (str), `seed` (int), `cli` (object of all CLI parameters), `utc` (ISO-8601 Z), `hardware` (str, `platform.machine()` only), `cpu_count` (int),
`omp_num_threads` (str), `basic_pitch_version` (str), `basic_pitch_backend` (`"tensorflow"|"coreml"|"onnx"|"tflite"`), `vendored_rocksmith_commit` (str, `"unvendored"` before S-020).

**notes.json** (times in seconds of the original audio, before lead-in): `{schema_version, provenance, instrument, tuning:[int], capo, events:[{onset, offset, midi, velocity, bend_cents:[float]}], fretted:[{onset, offset, midi, velocity, string, fret}]}`.

**report.json**: `{schema_version, provenance, lead_in:{pad_s, offset_s, dropped_early, first_downbeat_s}, grid:{beats (count), bpm_median, unsteady}, package?:{psarc, sha256, wem_source:"wwise"|"wem", wem_seconds}, counts:{events, dropped, dropped_fraction, chords, group_size_histogram:{"1":n,...}},
quality:{note_density, low_velocity_fraction, dropped_fraction}, warnings:[str], stages:[{name, seconds}]}`.

**params.json**: `{schema_version, guitar:{onset_threshold, frame_threshold, minimum_note_length_ms}, bass:{…}, tuning_log:[{config:{…}, f1_micro, n_notes, set:"guitarset-tuning", utc}]}`;
`tuning_log` is empty until S-010 writes it; `set` must be `"guitarset-tuning"` (T-040 rejects any other value).

**results/final_runs.json**: `{schema_version, runs:[{n, utc, benchmark_commit, params_sha256, datasets_sha256, instrument, f1_micro, f1_default_params}]}`; mirrored by `results/final_runs.log`.

**results/benchmark.json**: `{schema_version, provenance, datasets_sha256:{name:sha256}, citations:[str], wall_clock_s:{phase:s}, guitar:{heldout:{set:"egset12", label:"held-out", p, r, f1, ci95:[lo,hi], n_notes, n_pieces, excluded:[{id, reason}], f1_with_exclusions, f1_at_100ms, f1_default_params},
upper_bound:{set:"guitarset", label:"in-training upper bound", p, r, f1, n_notes, n_excerpts (processed), excluded:[{id, reason}]}, string_fret_agreement:{guitarset, egset12}, beat_accuracy:{within_20ms, within_70ms}, chord_recall}, bass:{set:"slakh2100-redux-test", label:"synthetic bass", p, r, f1, ci95, n_notes, n_tracks, excluded:[…]}|{"status":"not measured","reason":str}}`.

**scripts/benchmark.py** CLI: `benchmark.py --datasets DIR --out results/ [--tune | --final] [--instrument guitar|bass|both]`; the pure functions T-040 calls live in `tests/helpers/benchmark_checks.py` (D-023 item 1): `check_tuning_log(params_path) -> list[str]`, `cache_key(path, lock_hash) -> str`, `micro_f1(counts) -> float`.

**results/e2e.json**: `[{case, instrument, psarc_sha256, verify:{ok, checks:[{id, passed, detail}]}, exit_code, dropped_fraction}]`. **results/env.json**: `{os, python, basic_pitch_backend, lock_sha256}[]` (one entry per CI runner).

**ids.json** (work dir, and per case at `tests/oracle/package/<case>/ids.json`): `{"main": {soundbank_id, file_id, sound_id, parent_bus_id, action_id}, "preview": {…}, "persistent_id": str, "master_id": int, "dlc_key": str}` (`dlc_key` only in the work-dir file; D-027 item 11).

**events_raw.json** (work dir and `--events-json`): `{schema_version, events:[{onset, offset, midi, velocity, bend_cents:[float]}]}`; times in seconds of the original audio (before lead-in).
**state.json** (work dir): `{schema_version, stage, audio_sha256, params_sha256, stages_done:[str], utc}`.
**results/final_runs.log**: one line per `--final` row, `n<TAB>utc<TAB>benchmark_commit<TAB>params_sha256<TAB>instrument<TAB>f1_micro`; created by `scripts/benchmark.py`, checked by `.github/workflows/results.yml` (S-010).
**a2rs/_build_info.json**: `{"git_commit": str, "built_utc": ISO}`. **a2rs/_vendor/VENDORED.md**: lines `<relative path>: <upstream commit>`.

**tests/expected/psarc_entries_{guitar,bass}.json**: `{"schema_version":1,"entries":[str]}` with tokens `<key>`, `<arr>`, `<fileid>`, `<mainbank>`, `<previewbank>`.
**a2rs/_build_info.json** (supersedes the line above): `{"git_commit": str, "lock_sha256": str, "built_utc": ISO}`; `"unknown"` when absent. **final_runs rows** add `datasets_sha256`; rows of one `--final` invocation share `n`.

**v3.6 (D-026).** `provenance.params_path`: str | null. `e2e.json` rows add `flags:[str]`. `results/perf.json` = `[{case, seconds, peak_rss_mb, machine}]`. `final_runs.log` columns: `n, utc, benchmark_commit, params_sha256, datasets_sha256, instrument, f1_micro`. `benchmark.json` holds the default-parameter F1 as a field `heldout.f1_default_params`. `tests/fixtures/generated/t023_thresholds.json` = `{guitar, bass, U_guitar, U_bass}`; `fixture_facts.json` = `{<fixture>: {max_fret, capo, ignore_count, notes_outside_anchor, monotone}}`; `loudness.json` = `{wav, ogg, flac}`.

**v3.7 (D-027).** `loudness.json` = `{wav:{L,volume}, ogg:{L,volume}, flac:{L,volume}}`; `report.json` `package` adds `verify_ok: bool`, `verify_failed: [str]`; `benchmark.json` has no `default_params_f1` (use `guitar.heldout.f1_default_params`, `bass.f1_default_params`); run count = distinct `n` in `runs`; work-dir `ids.json` adds `dlc_key`.
