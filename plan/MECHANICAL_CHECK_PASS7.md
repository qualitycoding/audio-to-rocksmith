# Mechanical check, pass 7 (MC-701 onwards)

Run 2026-12-04 by a fresh-context agent that executed the scripts listed below. Snapshot: branch `review/plan-v3` at HEAD `b64d8b6`. Two run-7 commits landed while the check was running (`845e741` pre-mortem run 7, `b64d8b6` cold read pass 7); the plan files were identical between `aa1dec1` (plan v3.6) and `b64d8b6`, so the findings apply to both. No plan file was edited; this file is the only output written to the repository. Conventions: plan/PROTOCOL.md "Reference conventions" and "Precedence"; historic logs (`COLD_READ*.md`, `MECHANICAL_CHECK*.md`, `REVIEW.md`, `premortem/round-*.md`, `BLOCKED.md`, `DEVIATIONS.md`) excluded from reference checks.

**Total failure count: 9** (distinct defects, one reference each, MC-701 to MC-709). Checks 1, 2, 4, 6, 7, 8, 10, 11 and 12 show zero failures. S-002's done-when requires the highest-numbered MECHANICAL_CHECK file to show 0 failures, so this pass does not satisfy it.

## Results by check

| Check | Subject | Failures | Script |
|---|---|---|---|
| 1 | Every T-ID (incl. lettered) in non-excluded docs exists in tests/SPEC.md; every SPEC test referenced by a step or TRACEABILITY | 0 | check_refs.py |
| 2 | S-/D-/A-/R-/C-/DEV-/G- references resolve; `D-02x item N` (incl. `2b`) resolve | 0 | check_refs.py |
| 3 | Prose counts (54/58, 17/9/16/12/4, 25 steps, 3 gates), claims counts and dropped list, risk series, run counts vs files and state.json | 3 (MC-701 to MC-703) | check_counts.py |
| 4 | PLAN.md dependencies acyclic; glance order topological; S-025 depends on S-024 | 0 | check_struct.py |
| 5 | Backticked repo paths exist or are in a step Outputs line; D-025 item 18 and D-026 outputs present in their step's Outputs line | 2 (MC-704, MC-705) | check_paths.py, check_extra.py |
| 6 | JSON parses; `.checkpoints/state.json` keys match the PROTOCOL schema; `done` steps have a date | 0 | check_struct.py |
| 7 | Every risk-register row has a valid status (151 rows) | 0 | check_struct.py |
| 8 | Exit codes in DECISIONS (D-011 table, D-002 error classes) agree with tests/SPEC.md | 0 | check_struct.py |
| 9 | Function signatures in the D-002 table agree with text in D-023..D-026 (and the D-002 Meta default) | 1 (MC-706) | check_sigs.py, check_extra.py |
| 10 | No SPEC row combines `--resume-from` with `--events-json` | 0 | check_struct.py |
| 11 | D-002 python block parses; dataclass field order valid | 0 | check_struct.py |
| 12 | RunArgs fields (D-025 item 16) match the D-011 synopsis flags (30 flags, 30 fields) | 0 | check_struct.py |
| 13 | Every file a decision calls frozen or hashed is covered by the S-003 hash-list wording | 3 (MC-707 to MC-709) | check_struct.py |

Counts verified in check 3: SPEC has 54 base IDs and 58 with lettered variants, split unit 17, integration 9, package/oracle 16, operational 12, benchmark 4; 25 step headings; 3 gates; `claims.json` has 39 live claims (18 verified, 11 corroborated, 4 single-source, 2 refuted, 4 unverified, matching `state.json`) and 2 dropped (C-010, C-019), which with the live claims cover C-001..C-041 with no gap; 151 risk rows match the PLAN series ranges; 22 assumptions; 12 DEV entries; 3 research rounds matching `state.json`; the mechanical-check reports (passes 1-2, PASS3-PASS6) number six; run 5 (26 cold-read items, 26 mechanical failures) and run 6 (21 cold-read items, 18 mechanical failures) match BLOCKED.md and DEV-012; run 7 has a cold-read report (`COLD_READ_PASS7.md`, 22 items) and a pre-mortem report (`round-14-independent.md`).

## Failures

**MC-701 [check 3]** `tests/SPEC.md:95` (v3.3 notes): "Counts: 54 base IDs, 58 with lettered variants (unit 17, integration 9, package/oracle 15, operational/security/perf 12, benchmark 4)". The category figures sum to 57, not 58. The defined split is 17/9/16/12/4 (SPEC sections; `tests/SPEC.md:101`; `plan/DECISIONS.md:556`; `plan/PLAN.md:10`). The sentence is a stale v3.3 note; correct the figure to 16 or remove it.

**MC-702 [check 3]** `.checkpoints/state.json:82` (`premortem.rounds` = 6). `premortem/` holds seven independent round files: round-2, round-4, round-6, round-8, round-10, round-12 and round-14-independent.md. The last is run 7 (DEV-012). It was committed in `845e741`, but the state file was not updated and still says run 6 is the last. Set `premortem.rounds` to 7 and record run 7 in `awaiting`/`notes`.

**MC-703 [check 3]** `.checkpoints/state.json:85` (`coldread.passes` = 6). `plan/` holds seven cold-read reports: `COLD_READ.md` (passes 1-2), `COLD_READ_PASS3.md`, `_PASS4`, `_PASS5`, `_PASS6` and `_PASS7` (committed in `b64d8b6`, 22 items). That is seven passes. Set `coldread.passes` to 7.

**MC-704 [check 5]** `plan/DECISIONS.md:557` (D-026 item 6): "in addition to `S13-bwv0573/`". As written, the backticked path does not resolve from the repository root. The intended path is `research/spikes/S13-bwv0573/` (S-005 Outputs, `plan/PLAN.md:124`). Write the full path.

**MC-705 [check 5]** `plan/DECISIONS.md:146` ("Patches (each in `PATCHES.md`)") and `plan/PLAN.md:301` (S-020 action 2: "record a diff in PATCHES.md"). S-020 creates `PATCHES.md`, but its Outputs line (`plan/PLAN.md:303`: `a2rs/_vendor/rocksmith/**`, `a2rs/_vendor/VENDORED.md`) does not list it. Add it with a full path. The same defect was raised as MC-207 in pass 1 and is still open.

**MC-706 [check 9]** `plan/DECISIONS.md:78` (D-002 block, `Meta`): `builder_version: str = "a2rs"`. `plan/DECISIONS.md:464` (D-023 item 7): `builder_version: str = "a2rs <version>"`. D-023 says it overrides earlier text, and D-024 item 11 treats the installed version as the runtime default. Change the D-002 default to match D-023.

**MC-707 [check 13]** `tools/crosscheck/check.js`. Named as frozen and hashed by `plan/DECISIONS.md:502` (D-024 item 8), `:559` (D-026 item 8, whose hash list names it) and `:564` (D-026 item 13). The S-003 action 4 hash-list wording (`plan/PLAN.md:142`: "all test files, small fixtures, oracle files, schema and expected files and the generators") does not cover it, because it sits under `tools/` and is not a test file, fixture, oracle or generator. Add it to the S-003 wording.

**MC-708 [check 13]** `scripts/benchmark.py`. `plan/DECISIONS.md:546` (D-025 item 18) lists it as an S-003 output that receives the FROZEN header before hashing, and `plan/PLAN.md:143` lists it as an S-003 output. The S-003 action 4 wording (`plan/PLAN.md:142`) does not cover it, and the hash list in D-026 item 8 (`plan/DECISIONS.md:559`) omits it. The decisions disagree and the plan does not settle it. Decide whether it is hashed, then state that in S-003 action 4 and in D-026 item 8.

**MC-709 [check 13]** `scripts/wwise_selftest.py`. The same situation as MC-708 (`plan/DECISIONS.md:546`; `plan/PLAN.md:143`; `plan/PLAN.md:142`; `plan/DECISIONS.md:559`).

## Scripts (all in /tmp/mc7/)

- `/tmp/mc7/common.py`: repository root, exclusion patterns, scope of non-excluded docs.
- `/tmp/mc7/defs.py`: defined IDs (SPEC tests, step headings, gates, assumptions, decisions and item numbers, risks, claims, dropped claims, DEV entries).
- `/tmp/mc7/check_refs.py`: checks 1 and 2.
- `/tmp/mc7/check_counts.py`: check 3.
- `/tmp/mc7/check_struct.py`: checks 4, 6, 7, 8, 10, 11, 12 and 13.
- `/tmp/mc7/check_paths.py`: check 5 (backticked paths, Outputs coverage, D-025 item 18 and D-026 outputs).
- `/tmp/mc7/check_sigs.py`: check 9 (call-style signatures).
- `/tmp/mc7/check_extra.py`: check 5 (files named in step Actions but absent from Outputs) and the Meta default part of check 9.
- `/tmp/mc7/run_all.py`: runs all of the above (`python3 /tmp/mc7/run_all.py`). The matchers were also tested on synthetic defects (T-080, D-027, D-023 item 33, DEV-013, R-999 and a dropped claim are all reported; CR-313 and MC-502 are not mistaken for R- or C- IDs).

## Exemptions applied (not counted)

- Upstream Rocksmith2014.NET paths (`src/…`, `IntegrationTests/…`, `PSARC.Tests/…`, `Rocksmith2014.Audio/Wwise/Wwise.fs`, `songs/arr/…`, `audio/windows/…`, `test/*/metadata.yaml`, `Originals/…`, `Rocksmith2014/dlc/`) are not repository paths. 40 tokens were skipped on that ground.
- Runtime directories (`work/`, `out/`, `refs/`, `results/`) and the shorthand `rocksmith/…` and `res/…` (meaning `a2rs/_vendor/…`) are exempt.
- `package/<case>/` and `sng/<case>.sng` (`plan/DECISIONS.md:416`) are anchored by "Outputs under `tests/oracle/`" and by the S-005 Outputs pattern `tests/oracle/**`.
- `GENERATOR.md` (S-005 action 3) sits under `tests/oracle/**`.
- Bare file names (`report.json`, `ids.json`, `crypto.py` and similar) are not repository paths and are not counted, following the convention in MECHANICAL_CHECK_PASS4 and PASS5. `PATCHES.md` is counted under MC-705 because a step creates it.
- Check 9 false positive: `bnk.write(project, ids, "main"/"preview")` (`tests/SPEC.md:57`) is read as a value of `which`, not a parameter name. Not counted.

## Observations outside checks 1 to 13 (not counted)

- O-1 `tests/SPEC.md:41` (T-024): "`--review` stops after writing notes.mid, arrangement.xml, pianoroll.png". D-026 item 4 (`plan/DECISIONS.md:555`) adds `notes.json` and `report.json`. Under the precedence rule in PROTOCOL.md the SPEC row is the defect, so it needs editing.
- O-2 `plan/PLAN.md:389` (S-025 actions): "exit codes 10–13", while the same step adds the verify stage with exit 14 (`plan/PLAN.md:383` and `:391`) and the D-011 table lists 14.
- O-3 `plan/PLAN.md:14`: the change-log list stops at v3.5 and omits v3.4 and v3.6.
- O-4 `plan/SCHEMAS.md:30`: the `final_runs.log` column list is the pre-D-025 version. The v3.6 columns are at `plan/SCHEMAS.md:36` and govern (D-026 item 19).
- O-5 The excluded logs `plan/COLD_READ_PASS5.md` and `plan/COLD_READ_PASS6.md` record "54 base / 57 lettered" and "17/9/15/12/4" as consistent. The current figures are 58 and 17/9/16/12/4. The likely source of the stale figure is the v3.3 note at `tests/SPEC.md:95` (MC-701).
- O-6 S-002 done-when (`plan/PLAN.md:81`): `premortem/RISK_REGISTER.md` has 42 Critical or High rows and all 42 are open under PROTOCOL.md (`mitigated … awaiting independent confirmation`); none is `mitigated (confirmed in run N)`. The run-7 findings in `premortem/round-14-independent.md` (R-701 to R-709) are not yet in the register, and the summary in that report (9 findings, 1 High) is not reflected there.
- O-7 Check 5 found nothing missing from the Outputs lines for the D-025 item 18 and D-026 outputs. The only conflicts on that subject are in check 13 (MC-708 and MC-709).
