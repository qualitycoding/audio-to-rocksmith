# Mechanical check, pass 6 (MC-601 onwards)

Scope: branch `review/plan-v3` at commit e838517 (plan v3.5, after pre-mortem run 6 and cold read pass 6). Run by a fresh-context agent that executed the scripts below; no plan file was edited. Protocol basis: plan/PROTOCOL.md ("Reference conventions", "Precedence", "Rounds and counts"), with historical logs (COLD_READ*.md, MECHANICAL_CHECK*.md, REVIEW.md, premortem/round-*.md, BLOCKED.md, DEVIATIONS.md) excluded from reference checks.

**Total failure count: 18** (distinct defects; they produce 31 raw reference hits, listed under each entry). S-002 done-when requires the highest-numbered MECHANICAL_CHECK file to show 0 failures, so this pass does not satisfy it.

## Scripts

All in `/tmp/mc6/`:

| Check | Script | Result |
|---|---|---|
| shared loaders and ID definitions | `/tmp/mc6/common.py`, `/tmp/mc6/record.py` | n/a |
| (1) T-IDs | `/tmp/mc6/check1_tests.py` | 0 |
| (2) S/D/A/R/C/DEV/G refs and D-023/024/025 items | `/tmp/mc6/check2_refs.py` | 0 |
| (3) prose counts, run counts, risk series | `/tmp/mc6/check3_counts.py` | 10 (MC-601..MC-610) |
| (4) PLAN dependencies, glance order | `/tmp/mc6/check4_dag.py` | 0 |
| (5) backticked repo paths | `/tmp/mc6/check5_paths.py` | 4 defects, 16 refs (MC-611..MC-614) |
| (5b) D-025 item 18 outputs | `/tmp/mc6/check5b_d025_18.py` | 4 refs, 3 new defects (MC-614..MC-617) |
| (6) JSON parse, state.json schema | `/tmp/mc6/check6_json.py` | 1 (MC-618) |
| (7) risk-register status | `/tmp/mc6/check7_risk.py` | 0 |
| (8) exit codes | `/tmp/mc6/check8_exit_10_12.py` | 0 |
| (9) signatures, D-002 vs D-023/024/025 | `/tmp/mc6/check9_sigs.py` | 0 |
| (10) `--resume-from` with `--events-json` | `/tmp/mc6/check8_exit_10_12.py` | 0 |
| (11) D-002 block and dataclass order | `/tmp/mc6/check11_12_ast.py` | 0 |
| (12) RunArgs fields vs D-011 flags | `/tmp/mc6/check11_12_ast.py` | 0 |
| all checks, tally | `/tmp/mc6/run_all.sh` (raw log `/tmp/mc6/failures.jsonl`) | 31 raw hits |

Counts checked and consistent: 57 defined test rows, 54 base IDs, category split 17/9/15/12/4 (SPEC sections and PLAN prose agree); 25 steps; 3 gates; 39 claims (18 verified, 11 corroborated, 4 single-source, 2 refuted, 4 unverified) match `research/claims.json` and `.checkpoints/state.json`; 138 risk rows, every series range complete (R-001..017, 101..145, 201..222, 301..321, 401..419, 501..514); 11 DEV IDs; 1793 reference occurrences examined by check 2.

## Failures

### Counts and run numbering (check 3)

**MC-601** `premortem/RISK_REGISTER.md:1`: header "independent runs 1–4 on 2026-12-03/04". Five independent runs are recorded (round-2, -4, -6, -8, -10 in `premortem/`) and run 6 (round-12) exists, so the header is stale.

**MC-602** `.checkpoints/state.json` `premortem.rounds` = 5. Six independent pre-mortem files exist: `round-2-independent.md`, `round-4-independent.md`, `round-6-independent.md`, `round-8-independent.md`, `round-10-independent.md`, `round-12-independent.md`.

**MC-603** `.checkpoints/state.json` `coldread.passes` = 5. Six cold-read passes exist (`COLD_READ.md` holds passes 1–2; `COLD_READ_PASS3.md` to `COLD_READ_PASS6.md` are one pass each).

**MC-604** `plan/PROTOCOL.md:17` "`round-10-independent.md` = 5 (the last permitted)". DEV-011 raised the cap to 6, and `round-12-independent.md` (run 6) is not in the mapping.

**MC-605** `plan/PROTOCOL.md:17` cold-read list ends at `COLD_READ_PASS5.md`; `plan/COLD_READ_PASS6.md` exists and is not listed.

**MC-606** `plan/PLAN.md:76` (S-002 step 1) "(max 5 runs in total)". PROTOCOL:17 raises the cap to 6 (DEV-011).

**MC-607** `plan/PLAN.md:3` status header still says S-002 is BLOCKED pending a decision on "authorise a sixth run", which DEV-011 has already recorded.

**MC-608** `HANDOFF.md:3` "PLAN v3.4 … S-002 run 5, the last allowed". The plan is v3.5, and run 6 is authorised.

**MC-609** `research/rounds/round-3.md:27` "(5 rounds; protocol max 6)". `state.json` and PLAN S-001 log three rounds; rounds 4–5 were invalidated by DEV-003.

**MC-610** `premortem/round-12-independent.md`: findings R-601..R-613 (13 rows) are absent from `premortem/RISK_REGISTER.md` and from the PLAN.md risk-series sentence (PLAN.md header, "Risks:" line).

### Output lists and paths (checks 5 and 5b)

**MC-611** `a2rs/_build_info.json`, not in any step's Outputs. Referenced at `plan/DECISIONS.md:348, 471, 489, 530` and `plan/PLAN.md:87` (S-004 v3.3 note: "writes `a2rs/_build_info.json` at build time"). The S-004 Outputs line (`plan/PLAN.md:101`) omits it; D-023 item 23 assigns it to "S-004's packaging config".

**MC-612** `scripts/write_build_info.py`, not in any step's Outputs. Referenced at `plan/DECISIONS.md:530` (D-025 item 12) as the writer of `a2rs/_build_info.json`. S-004 Outputs (`plan/PLAN.md:101`) omits it.

**MC-613** `a2rs/_vendor/VENDORED.md`, missing from S-020 Outputs. Referenced at `plan/DECISIONS.md:348, 471, 510, 537`, `plan/PROTOCOL.md:32`. S-020 action 3 writes it, but the S-020 Outputs line (`plan/PLAN.md:300`) lists only `a2rs/_vendor/rocksmith/**`.

**MC-614** `.github/workflows/results.yml`, missing from S-010 Outputs. Referenced at `plan/DECISIONS.md:475, 536` (D-025 item 18 says it is an S-010 output), `plan/PLAN.md:225` (twice, in the S-010 v3.5 note), `plan/SCHEMAS.md:30`. The S-010 Outputs line (`plan/PLAN.md:235`) omits it.

**MC-615** `results/final_runs.log`, missing from S-010 Outputs (`plan/PLAN.md:235`). D-025 item 18 names it as an S-010 output, and the note at `plan/PLAN.md:225` says "Outputs include `results/final_runs.log`", but the Outputs line does not list it.

**MC-616** `a2rs/meta.py`, missing from S-011 Outputs (`plan/PLAN.md:157`: `a2rs/audio.py, a2rs/provenance.py, a2rs/cli.py, a2rs/errors.py`). D-025 item 18 says "S-011 Outputs add a2rs/meta.py and a2rs/io.py".

**MC-617** `a2rs/io.py`, missing from S-011 Outputs (`plan/PLAN.md:157`), same reference as MC-616.

Files D-025 item 18 places under S-003 (`tools/crosscheck/check.js`, `scripts/benchmark.py`, `scripts/wwise_selftest.py`, `tests/conftest.py`, `tests/helpers/**`, `tests/fixtures/generated/t023_thresholds.json`) and under S-022 (`a2rs/package/ids.py`, `a2rs/package/volume.py`) are listed in those Outputs lines and pass.

### State file (check 6)

**MC-618** `.checkpoints/state.json`, `benchmark` object has only `done`. PROTOCOL's checkpoint schema lists `benchmark.f1` among the keys without a condition. If it is meant to appear only after S-010, the schema should say so; otherwise add `f1: null`.

## Exemptions applied (not counted)

- `plan/PROTOCOL.md` "Step numbering" names the reserved gap ranges `S-006..S-009` and `S-026..S-029`. These are convention text, so check 2 exempts them.
- `a2rs/_testing.py` appears only as "is removed" (`plan/DECISIONS.md:446`, D-023 item 1), so it is not required to exist.
- `a2rs/_vendor/*/LICENSE*` (`plan/DECISIONS.md:425`, D-022) is a glob. Its concrete instances are covered by the S-020 `a2rs/_vendor/rocksmith/**` line and the S-023 `a2rs/_vendor/wwise_templates/*` line, so it is cleared manually.
- `tests/helpers.bnk.parse` (`tests/SPEC.md:57`) is a dotted module reference, not a path.
- Runtime and results prefixes (`work/`, `out/`, `refs/`, `results/`) are exempt from existence checks; the results.yml and final_runs.log outputs are still checked for Outputs coverage by check 5b.
- Short vendored paths `rocksmith/…` and `res/…` resolve to `a2rs/_vendor/…`.

## Observations (not counted; for the human)

1. The D-002 python block (`plan/DECISIONS.md`, first `python` fence) parses with `ast.parse` and its dataclass field order is valid, but it does not execute on its own: `@dataclass`, `Path`, `Literal`, `np` and `ET` are used without imports. S-003 copies the block, so it will fail with `NameError` unless the imports are added.
2. `.checkpoints/state.json` `steps.S-002.status` = `in_progress`, while `plan/PLAN.md:3` says S-002 is BLOCKED. `awaiting` says run 6 is pending. The two disagree on status.
3. `plan/DECISIONS.md` D-010 still says the package is written to `out/<song>_p.psarc`; D-024 item 19 (which wins) gives `<out>/<dlc_key lower>_p.psarc`. Stale text, resolved by precedence.
4. `C-019` is missing from `research/claims.json` (IDs run C-001..C-041 except C-010 and C-019), and it is not in the `dropped` list. Nothing references it.
5. Check 9 found no signature text in D-023..D-025 for `chords.group`, `meta.dlc_key` or `package.ids.load_or_draw`, so those were compared against the D-002 table only.
6. `HANDOFF.md` precedence line omits D-025 (also noted by cold read pass 6).
