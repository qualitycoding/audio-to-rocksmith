# Mechanical reference check — pass 9 (S-002, independent run 9, plan v3.8)

Branch `review/plan-v3`. Inputs: plan/PROTOCOL.md (Reference conventions, Precedence), plan/PLAN.md, plan/DECISIONS.md (D-001..D-028), plan/SCHEMAS.md, plan/ASSUMPTIONS.md, plan/GATES.md, plan/GATE_LOG.md, plan/ENVIRONMENT.md, plan/TRACEABILITY.md, plan/PROFILE.md, premortem/RISK_REGISTER.md, tests/SPEC.md, HANDOFF.md, README.md, research/claims.json, .checkpoints/state.json, DEVIATIONS.md (for DEV IDs only). Historical logs (COLD_READ*.md, MECHANICAL_CHECK*.md, REVIEW.md, premortem/round-*.md, DEVIATIONS.md) are quotations and excluded from reference checks. No plan file was edited.

**Total failures: 10** (MC-901..MC-910). Checks 3, 4, 6, 7, 8, 10, 11 and 12 pass with no failures. Checks 1, 2, 5, 9 and 13 each have at least one failure (see table).

| Check | Scope | Failures |
|---|---|---|
| 1 | T-IDs in non-excluded docs resolve; each SPEC test covered by a step or TRACEABILITY | 0 |
| 2 | S-/D-/A-/R-/C-/DEV-/G- references and ranges; D-023..D-028 item N (incl. 2b) | 2 (MC-901, MC-902) |
| 3 | counts: 54/58, 17/9/16/12/4, 25 steps, 3 gates, claims, risk series, run counts | 0 |
| 4 | PLAN dependencies acyclic; glance order topological | 0 |
| 5 | backticked repo paths; decision-named outputs vs owning step Outputs | 5 (MC-903..MC-907) |
| 6 | JSON parses; state.json keys vs PROTOCOL schema; done steps dated | 0 |
| 7 | risk-register status vocabulary | 0 |
| 8 | exit codes: D-002 error classes, D-011 table, SPEC | 0 |
| 9 | D-002 signatures vs D-023..D-028 text | 1 (MC-908) |
| 10 | no SPEC row combines --resume-from with --events-json | 0 |
| 11 | D-002 python block parses; dataclass field order | 0 |
| 12 | RunArgs fields vs D-011 flags | 0 |
| 13 | frozen / hashed items covered by the S-003 hash-list wording | 2 (MC-909, MC-910) |

Scripts (all in /tmp/mc9/; `run_all.sh` regenerates the combined output in /tmp/mc9/output.txt):
- common.py (shared loaders, ID universe, reference regexes)
- check_refs2.py (checks 1, 2 and D-02x item references; supersedes the first draft, which did not handle bare T-053/T-072/T-075)
- check_tests_steps.py (check 1, SPEC coverage)
- check_counts.py (check 3)
- check_graph.py (check 4)
- check_paths.py (extracts backticked path tokens to /tmp/mc9/path_results.json)
- check_paths3.py (check 5, general paths with exemption classes)
- check_paths2.py (check 5, decision-named outputs against the owning step's Outputs line)
- check_misc.py (checks 6, 8, 10, 11, 12)
- check_register.py (check 7)
- sig_mentions.py (check 9)
- check_frozen.py (check 13)

## Failures

**MC-901 — check 2 (undefined step ID).** `S-005a`
- Refs: plan/PLAN.md:109 (S-005 v3.8 note); plan/DECISIONS.md:604 (D-028 item 2).
- No `### S-005a` heading, no glance entry, no state.json key. The sub-parts are described inline only.
- Fix: define them as named sub-steps of S-005 (with Outputs and Done-when), or rename them in the text as "S-005 part (a)".

**MC-902 — check 2 (undefined step ID).** `S-005b`
- Refs: plan/PLAN.md:109; plan/DECISIONS.md:604.
- Same as MC-901.

**MC-903 — check 5 (named file with no owning step).** `scripts/check_no_dotnet.py`
- Named by D-028 item 11 (plan/DECISIONS.md:613) as the static NFR-6 check on Windows.
- Not in any step's Outputs line, and no step owns it.
- Script: check_paths2.py, check_paths3.py (unexplained list).
- Fix: add it to an Outputs line (S-004 is the natural owner, since it writes the CI workflow) or name the owner.

**MC-904 — check 5 (named output missing from owning step).** `scripts/fetch_assets.py`
- Owner S-004 per D-028 item 3 (plan/DECISIONS.md:605). The S-004 header (plan/PLAN.md:87) says S-004 writes it.
- Missing from the S-004 Outputs line (plan/PLAN.md:102). Listed in no step.
- Script: check_paths2.py, check_paths3.py.

**MC-905 — check 5 (named output missing from owning step).** `NOTICE`
- D-028 item 3 (plan/DECISIONS.md:605): "S-004 Outputs add `LICENSE`, `NOTICE`".
- S-004 Outputs (plan/PLAN.md:102) lists LICENSE but not NOTICE.
- Script: check_paths2.py.

**MC-906 — check 5 (named output missing from owning step).** `a2rs/_backend.py`
- D-028 item 24 (plan/DECISIONS.md:626): created in S-004.
- Not in S-004 Outputs (plan/PLAN.md:102). The only cover is S-003's broad `a2rs/**` (plan/PLAN.md:145), which is not the owning step.
- Script: check_paths2.py.

**MC-907 — check 5 (named output missing from owning step).** `a2rs/assets.py`
- D-028 item 3 (plan/DECISIONS.md:605) names S-021 as owner.
- S-021 Outputs (plan/PLAN.md:324) lists only `a2rs/sng/**` and its LICENSE. The only cover is S-003's broad `a2rs/**`.
- Script: check_paths2.py.

**MC-908 — check 9 (interface with no D-002 row).** `a2rs.assets.path`
- Used in D-028 item 3 (plan/DECISIONS.md:605) and in S-023 action 0 (plan/PLAN.md:357).
- No row in the D-002 table (plan/DECISIONS.md:105–136), so S-003 Action 1 ("every interface in D-002") does not stub it and no signature is fixed. The raised error (InputError, exit 2) is stated only in prose.
- Script: sig_mentions.py (`assets.path` is the only name in D-023..D-028 text with no D-002 row).
- Fix: add a row, e.g. `a2rs.assets.path | (name: str) -> Path | D-028 item 3; raises InputError`.

**MC-909 — check 13 (frozen by definition, not in the hash-list wording).** `tests/SPEC.md`
- D-028 item 10 (plan/DECISIONS.md:612) defines the frozen set as "every file under tests/ except FROZEN_MANIFEST.sha256", which takes in tests/SPEC.md.
- tests/SPEC.md line 1 says "Test specification (NOT FROZEN)". S-003 Action 4 (plan/PLAN.md:144) hashes test files, small fixtures, oracle, schema and expected files, generators and check.js, not SPEC.md.
- Script: check_frozen.py.
- Fix: either exclude SPEC.md from the frozen set in D-028 item 10 (and say so in SPEC), or name it in S-003 Action 4 and drop "NOT FROZEN".

**MC-910 — check 13 (frozen by definition, in no hash list).** `tests/fixtures/rsnet/PATHS.md`, `tests/fixtures/rsnet/MANIFEST.md`, `tests/fixtures/rsnet/LICENSE-Rocksmith2014.NET`
- All are under tests/, so frozen by D-028 item 10.
- PATHS.md and MANIFEST.md are written by S-005 (plan/PLAN.md:125) and are hashed by neither FROZEN_MANIFEST nor rsnet MANIFEST.sha256 (which hashes the fetched fixtures). LICENSE-Rocksmith2014.NET is committed and named by no list.
- The git-ignored fetched fixtures are covered only by `tests/fixtures/rsnet/MANIFEST.sha256`, not by the S-003 wording. This is noted; it is not counted separately.
- Script: check_frozen.py.
- Fix: name these in S-003 Action 4, or state that the rsnet tree is hashed by its own manifest and excluded from the frozen set.

## Observations (not counted)

- **O-1, fetch-assets subcommand.** D-028 item 3 gives S-025 ownership of `a2rs fetch-assets`. The D-011 CLI synopsis (plan/DECISIONS.md:295–302) does not show it, and S-025 Outputs (plan/PLAN.md:394) names only pipeline.py, not cli.py.
- **O-2, committed runtime assets.** S-022 Outputs `a2rs/_vendor/res/**` (plan/PLAN.md:343) and S-023 Outputs `a2rs/_vendor/wwise_templates/*` (plan/PLAN.md:361) list committed outputs. D-028 item 3 says these are not committed (fetched into A2RS_ASSET_DIR). D-028 wins by the precedence rule, so these Outputs lines are stale.
- **O-3, A-021.** plan/ASSUMPTIONS.md:28 still says the Rocksmith2014.NET assets are redistributed and listed in THIRD_PARTY.md. D-028 item 3 supersedes this.
- **O-4, BLOCKED.md.** plan/PROTOCOL.md:10 still describes BLOCKED.md as a repo-root file with a fixed format. It was removed in v3.8 (D-028 item 25; DEV-014). Other mentions are treated as conceptual, per the reference conventions.
- **O-5, S-025 exit codes.** plan/PLAN.md:393 says "exit codes 10–13", while the same step adds the verify stage (exit 14; plan/PLAN.md:387 and evidence line 395).
- **O-6, stale register text.** premortem/RISK_REGISTER.md R-112 (line 38) and R-139 (line 65) still describe exit 4 for more than 1 % dropped notes. D-024 item 1 supersedes this (RangeError only above 10 %, or above 1 % with --strict). Both rows are `mitigated (confirmed in run 5)`.
- **O-7, S-002 done-when.** PLAN.md:81 requires 0 open Critical/High. R-701 and R-801 (both High, "mitigated in v3.x — awaiting independent confirmation") still count as open. R-001 and R-003 are `accepted (human, gate-dependent)` per D-028 item 6 and do not count. R-701 is not in the run-8 confirmation list in D-028 item 6.
- **O-8, run counts.** premortem: 8 independent report files = 8 runs (state.json premortem.rounds = 8). Cold read: 7 files hold 8 passes, because COLD_READ.md contains passes 1 and 2 (PROTOCOL.md:17). Mechanical: 7 files hold 8 passes (MECHANICAL_CHECK.md contains passes 1 and 2). state.json coldread.passes = 8 matches the pass count, not the file count. Treated as consistent.
- **O-9, citations of excluded logs.** MC-IDs and CR-IDs cited in DECISIONS (e.g. MC-502, MC-801..MC-810, CR-331) are defined only in excluded pass logs. They are outside the families checked here and were not counted.
- **O-10, S-002 gate.** Once MC-901..MC-910 are fixed and run 9 confirms R-701 and R-801..R-811, the S-002 done-when for the mechanical check (highest-numbered MECHANICAL_CHECK*.md = 0 failures) can be met. This pass does not meet it.

## What passed (evidence in /tmp/mc9/output.txt)

- **Check 1.** All 58 SPEC rows (54 base IDs, with bare T-053, T-072 and T-075 expanded to their lettered variants) are referenced by a PLAN step and by TRACEABILITY. Every T-reference in the non-excluded docs exists in SPEC.
- **Check 2.** About 360 distinct IDs and 47 ranges in the non-excluded docs resolve. 185 D-023..D-028 item references resolve, including D-024 item 2b (this count also includes a few references in DEVIATIONS.md and REVIEW.md). S-006..S-009, S-015 and S-026..S-029 appear only in the gap description at plan/PROTOCOL.md:28.
- **Check 3.** 25 steps and 3 gates. Test split: unit 17, integration 9, package/oracle 16 rows (15 base), operational 12 rows (9 base), benchmark 4, totalling 58 rows and 54 base IDs. Claims: 39 live (18 verified, 11 corroborated, 4 single-source, 2 refuted, 4 unverified), matching state.json; dropped C-010 and C-019 are referenced nowhere. Risk series 1–17, 101–145, 201–222, 301–321, 401–419, 501–514, 601–613, 701–709 and 801–811 are complete, with 171 rows in total.
- **Check 4.** 25 steps with Depends lines; no cycles; glance order is a topological order; glance arrows match the Depends lines.
- **Check 5.** Of 301 backticked path-like tokens, 18 exist and 14 exist by basename. The rest are listed in a step Outputs line, or fall into an exemption class: runtime work/out artefacts, fetched upstream fixture paths, git refs and actions, Wwise/game/PSARC-internal paths, the conceptual BLOCKED.md, and run-9 outputs. Two remain unexplained (MC-903, MC-904).
- **Check 6.** 14 JSON files parse. state.json has every PROTOCOL key; step statuses are valid; S-000 and S-001 (done) carry dates.
- **Check 7.** 171 statuses, all valid. The statuses that D-027 item 1 and D-028 item 6 name match the register.
- **Check 8.** D-002 error classes (2, 3, 4, 5, 7, 10, 11, 12, 13, 14) agree with the D-011 table. The SPEC exit mentions (11, 12, 14, 2) agree.
- **Check 9.** 37 names checked. Where D-023..D-028 text gives a signature (apply_lead_in, validate.check, arrangement.build, default_tone, write_tone, parse_arrangement, parse_fretnotes, package.build, volume.compute, appid.create, toolkit.create, showlights.create, clean.run, provenance.collect, params.load, ParsedXml, beats.grid, sng.from_xml, pipeline.run, RunArgs) it agrees with the D-002 row. The one gap is assets.path (MC-908), which has no row.
- **Check 10.** No SPEC row combines --resume-from and --events-json; D-024 item 2 states they are exclusive.
- **Check 11.** The D-002 python block parses (25 top-level nodes); 16 dataclasses have no default-before-non-default ordering problems.
- **Check 12.** The 31 RunArgs fields map one-to-one to the D-011 flags. The only extra flag, `xml`, belongs to the `verify` synopsis.
- **Check 13.** Covered: `tools/crosscheck/check.js`, `tests/helpers/**`, `tests/conftest.py`, `tests/oracle/**`, `tests/schema/**`, `tests/expected/**`, the generated fixtures and generators. Not covered: MC-909 and MC-910.
