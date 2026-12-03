# File schemas (fixed before the freeze; CR-216)

All JSON is UTF-8, `indent=2`, keys sorted, `schema_version: 1`.

**Provenance object** (D-014; embedded as `provenance` in notes.json, report.json, benchmark.json):
`git_commit` (str, `"unknown"` allowed), `lock_sha256` (str), `seed` (int), `cli` (object of all CLI parameters), `utc` (ISO-8601 Z), `hardware` (str), `cpu_count` (int),
`omp_num_threads` (str), `basic_pitch_version` (str), `basic_pitch_backend` (`"tensorflow"|"coreml"|"onnx"|"tflite"`), `vendored_rocksmith_commit` (str, `"unvendored"` before S-020).

**notes.json**: `{schema_version, provenance, instrument, tuning:[int], capo, events:[{onset, offset, midi, velocity, bend_cents:[float]}], fretted:[{onset, offset, midi, velocity, string, fret}]}`.

**report.json**: `{schema_version, provenance, lead_in:{pad_s, offset_s, dropped_early, first_downbeat_s}, grid:{beats, bpm_median, unsteady}, counts:{events, dropped, dropped_fraction, chords, group_size_histogram:{"1":n,...}},
quality:{note_density, low_velocity_fraction, dropped_fraction}, warnings:[str], stages:[{name, seconds}]}`.

**params.json**: `{schema_version, guitar:{onset_threshold, frame_threshold, minimum_note_length_ms}, bass:{…}, tuning_log:[{config:{…}, f1_micro, n_notes, set:"guitarset-tuning", utc}]}`;
`tuning_log` is empty until S-010 writes it; `set` must be `"guitarset-tuning"` (T-040 rejects any other value).

**results/final_runs.json**: `{schema_version, runs:[{n, utc, benchmark_commit, params_sha256, datasets_sha256, instrument, f1_micro, f1_default_params}]}`; mirrored by `results/final_runs.log`.

**results/benchmark.json**: `{schema_version, provenance, wall_clock_s:{phase:s}, guitar:{heldout:{set:"egset12", p, r, f1, ci95:[lo,hi], n_notes, n_pieces, excluded:[{id, reason}], f1_with_exclusions, f1_at_100ms, f1_default_params},
upper_bound:{set:"guitarset", label:"in-training upper bound", p, r, f1, n_notes, n_excerpts}, string_fret_agreement, beat_accuracy:{within_20ms, within_70ms}, chord_recall}, bass:{set:"slakh2100-redux-test", label:"synthetic bass", p, r, f1, ci95, n_notes, n_tracks, excluded:[…]}|{"status":"not measured","reason":str}}`.

**scripts/benchmark.py** CLI: `benchmark.py --datasets DIR --out results/ [--tune | --final] [--instrument guitar|bass|both]`; `benchmark.check_tuning_log(params_path) -> list[str]` (violations) is the function T-040 calls.

**results/e2e.json**: `[{case, instrument, psarc_sha256, verify:{ok, checks:[{id, passed, detail}]}, exit_code, dropped_fraction}]`. **results/env.json**: `{os, python, basic_pitch_backend, lock_sha256}[]` (one entry per CI runner).

**ids.json** (work dir and `tests/oracle/ids.json`): `{"main": {soundbank_id, file_id, sound_id, parent_bus_id, action_id}, "preview": {…}, "persistent_id": str, "master_id": int}`.
