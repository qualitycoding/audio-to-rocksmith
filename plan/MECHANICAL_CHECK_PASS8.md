# Mechanical check, pass 8 (plan v3.7, branch review/plan-v3)

Scope: the thirteen checks set in the request, run against the branch as committed at 2d20d92 with the working tree clean except for two files written by other runs during this check (see "Baseline"). No plan file was edited. Nothing was committed.

**Total failures: 10** (MC-801 to MC-810).

## Scripts (all in /tmp/mc8/)

| Script | Covers | Result |
|---|---|---|
| /tmp/mc8/common.py | shared loader: defined IDs, non-excluded document list | library |
| /tmp/mc8/check_ids.py | checks 1 and 2 (T-IDs, S/D/A/R/C/DEV/G resolution, ranges, D-02x item references) | 0 failures; 58/58 T-IDs referenced; 254 item references resolved |
| /tmp/mc8/check_rest.py | checks 3, 4, 6, 7, 8, 10, 11, 12 (automated part) | 1 failure (duplicate of MC-801) |
| /tmp/mc8/check_paths2.py | check 5 (repo-rooted backticked paths against step Outputs) | 1 failure (duplicate of MC-804); 113 tokens ok |
| /tmp/mc8/check_findings.py | assertions for each defect below, with line numbers | 10 findings |

Outputs: /tmp/mc8/fails_ids.json, fails_rest.json, fails_paths2.json, fails_findings.json. Run as `python3 <script>` from /tmp/mc8/.

## Baseline

- Premortem runs: 7 committed run files (round-2, -4, -6, -8, -10, -12, -14). state.json premortem.rounds = 7. Matches.
- Cold-read: 6 committed files (COLD_READ.md holds passes 1-2; PASS3 to PASS7). That is 7 passes, and state.json coldread.passes = 7. Matches under the protocol's pass count.
- Mechanical: 6 committed files before this run (MECHANICAL_CHECK.md, PASS3 to PASS7). This file is pass 8.
- Not in the baseline, written by other runs while this check ran and not read or edited here: premortem/round-16-independent.md (untracked) and plan/COLD_READ_PASS8.md (untracked). When they are committed, premortem.rounds and coldread.passes will need updating to 8 and 8.

## Results by check

1. **Test references (T-xxx).** PASS. All 58 defined variants are referenced by a step in PLAN.md or TRACEABILITY.md. No undefined reference in non-excluded documents. Bare T-053, T-072 and T-075 resolve to their lettered variants.
2. **Other ID references.** PASS. S, D (including D-006a, D-009a, D-009b, D-010a), A, R (160 rows), C (39 defined; dropped C-010 and C-019 are not referenced), DEV (13) and G (3) all resolve. D-023 to D-027 "item N" references (254 of them, including forms such as "D-023 1-5" and "D-024 3, 18-19") resolve, including the defined item 2b. The one reserved-gap mention (PROTOCOL.md:28, "Gaps (S-006..S-009, S-015, S-026..S-029)") is a documentary list and is exempt.
3. **Counts.** FAIL, 3 findings (MC-801, MC-802, MC-803). SPEC rows 58 variants, 54 base IDs, category split 17/9/16/12/4, steps 25, gates 3, claims 39 + 2 dropped with confidence counts equal to state.json: PASS. Premortem and cold-read baselines: PASS (see Baseline).
4. **Plan graph.** PASS. No dependency cycle. The glance order is topological. The glance dependencies match each step's Depends-on line for all 25 steps.
5. **Backticked paths and Outputs.** FAIL, 2 findings (MC-804, MC-805). 113 repo-rooted tokens resolve to a file or are covered by a step Outputs line. The named outputs of D-025 item 18 and of D-026 and D-027 are present in their steps' Outputs, except the two below.
6. **JSON and checkpoint.** PASS. All 15 .json files parse. state.json keys match the PROTOCOL schema. Both done steps (S-000, S-001) have dates. Gate entries are complete.
7. **Risk register statuses.** PASS. All 160 rows carry a valid status. No plain "mitigated". Rows read "mitigated in v3.x — awaiting independent confirmation (S-002 round 2)" with a trailing note are accepted as that status.
8. **Exit codes.** PASS. D-011, the D-002 exception classes and SPEC (exit 11, 12, 14) agree. The one "exit 127" hit (D-027 item 2) is the dotnet shim, not an a2rs code.
9. **Signatures.** FAIL, 2 findings (MC-806, MC-807). The D-002 table matches the text of D-023 to D-027 for chords.group, apply_lead_in (the signature), validate.check, arrangement.build, default_tone, write_tone, package.build, ids.load_or_draw, volume.compute, appid.create, toolkit.create, clean.run, provenance.collect, params.load, meta.sanitise, meta.dlc_key, Meta.builder_version (default "a2rs <version>"), pipeline.run and verify.run. The module name and the undefined return type do not match (below).
10. **--resume-from with --events-json.** PASS. No SPEC row or step combines them.
11. **D-002 Python block.** PASS. Parses with ast.parse. Dataclass field order is valid.
12. **RunArgs against D-011 flags.** FAIL, 1 finding (MC-808). The 31 RunArgs fields (artist, title and album from the grouped "artist/title/album" entry) map one-to-one to the D-011 synopsis flags and the stem argument. D-027 item 18 uses a flag that D-011 does not define.
13. **Frozen and hashed coverage.** FAIL, 2 findings (MC-809, MC-810). Every file that a decision calls frozen or hashed (tests/helpers/**, tests/conftest.py, tools/crosscheck/check.js, the generated fixtures, the JSON/XML/SNG/BNK/WEM/.sha256 data, the oracle and expected files) is inside the S-003 hash-list wording. scripts/benchmark.py and scripts/wwise_selftest.py are stated as not frozen in D-027 item 8 and PLAN S-003, but the text conflicts in the two places below.

## Failures

| ID | Check | Exact failing reference | Problem |
|---|---|---|---|
| MC-801 | 3 | plan/PLAN.md:12, "- Risks: premortem/RISK_REGISTER.md (R-001..R-017 author; R-101..R-145, R-201..R-222, R-301..R-321, R-401..R-419, R-501..R-514, R-601..R-613 independent)" | The risk series omits R-701..R-709 (nine rows, the run-7 series, all present in premortem/RISK_REGISTER.md). |
| MC-802 | 3 | plan/PROTOCOL.md:17, "`round-14-independent.md` = 7 (the last authorised)" | Same paragraph says the cap was "raised to 8 ... DEV-011/DEV-012/DEV-013". state.json awaiting says "run 8 (the last authorised, DEV-013)". The run count is contradictory. |
| MC-803 | 3 | plan/PLAN.md:76, "(max 7 runs in total: cap raised by the human, DEV-011/DEV-012)"; also plan/PLAN.md:3, "v3.6 (D-026) awaits run 7" | The S-002 cap is 7 here but 8 per DEV-013, PROTOCOL and state.json. The status line is stale (v3.6 and run 7). |
| MC-804 | 5 | plan/DECISIONS.md:576 (D-027 item 3), "records the layer actually returned in `research/spikes/S6-psarcjs-crosscheck/LAYER.md`" | LAYER.md is an S-003 output by D-027 item 3 but is not in the S-003 Outputs line (plan/PLAN.md, S-003). The file would not be produced by any listed step. |
| MC-805 | 5 | plan/DECISIONS.md:565 (D-026 item 13), "The Python job writes `crosscheck/<case>.psarc` and `crosscheck/<case>.sng.expected`"; D-027 item 3 says "S-024 writes `.sng.expected`" | Named as S-024 outputs but absent from the S-024 Outputs line. The `crosscheck/` directory is not one of the runtime directories the convention exempts. |
| MC-806 | 9 | plan/DECISIONS.md:585 (D-027 item 12), "`beats.apply_lead_in` first extends the supplied grid backwards" | Wrong module. The D-002 table, D-024 item 3, D-024 item 2b and SPEC T-027 all use `a2rs.pipeline.apply_lead_in`. |
| MC-807 | 9 | plan/DECISIONS.md:125 (D-002 table), "`a2rs.arrangement.parse_arrangement` ... `-> ParsedXml`" (also D-027 item 4, plan/DECISIONS.md:577) | ParsedXml is not defined in the D-002 type block or in the D-024 item 2b module map. The return type of a public interface is undefined. |
| MC-808 | 12 | plan/DECISIONS.md:591 (D-027 item 18), "unless `--preview-wem` is absent" | D-011 has no `--preview-wem`; the flag is `--audio-wem-preview` (RunArgs.audio_wem_preview in D-025 item 16). |
| MC-809 | 13 | plan/DECISIONS.md:547 (D-025 item 18), "S-003 Outputs also: ... `scripts/benchmark.py`, `scripts/wwise_selftest.py` ... the FROZEN header is added **before** hashing" | Still says the two stubs are hashed. D-027 item 8 says they are NOT frozen and carry no header. Precedence resolves it, but the text was not corrected in place. |
| MC-810 | 13 | plan/DECISIONS.md:581 (D-027 item 8), "later steps (S-010, S-016) own them" | scripts/benchmark.py is owned by S-010 (correct). scripts/wwise_selftest.py is an S-023 Outputs item in plan/PLAN.md (S-023). S-016 (fret mapping) owns neither. |

## Notes (not counted as failures)

- The PROTOCOL.md step-numbering sentence lists reserved gaps; it is documentary and exempt.
- plan/GATE_LOG.md still says "Cap raised to 6 (DEV-011)". It is a dated record, so it is historical, not a failure. The MC-802 and MC-803 fixes should not reuse it.
- tests/fixtures/rsnet/PATHS.md (read by the frozen tests/helpers/paths.py) is not in the D-027 item 8 "exactly" list, which names no .md files. S-003 action 4 covers it under "small fixtures", so it is not counted. The two wordings should be reconciled.
- D-023 item 1 says a2rs/_testing.py is removed; S-003 Outputs a2rs/** still covers the path by glob. Not a failure.
- research/spikes/S6-psarcjs-crosscheck/README.md cites the upstream fixture tests/Rocksmith2014.PSARC.Tests/test_p.psarc. It is an upstream-relative path, not a repo path, and is not counted.
- Glob Outputs such as "tests/**" and "a2rs/**" cover any path under them. That makes the Outputs check weaker for those trees than the named-output check above.
