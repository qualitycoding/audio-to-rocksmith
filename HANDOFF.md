# HANDOFF — audio-to-rocksmith (plan v3)

**Status: PLAN v3.9 — ACCEPTED by the human (DEV-015). Precedence: D-029 > D-028 > D-027 > D-026 > D-025 > D-024 > D-023 > earlier DECISIONS text. Implementation starts at S-004 on `impl/main` (created from branch `plan-frozen`) when the human says go.** Branch: `review/plan-v3`.

## Purpose
CLI that turns an isolated guitar or bass stem (WAV/FLAC/OGG) into a Rocksmith 2014 Remastered PC custom song (`*_p.psarc`).

## Active profiles
software, computational (plan/PROFILE.md).

## Reading order
0. plan/PROTOCOL.md — tiers, BLOCKED.md, branches, checkpoints, hand-off
1. plan/REVIEW.md — why v1 was replaced and what v3/v3.1 changed
2. plan/PROFILE.md, plan/ASSUMPTIONS.md
3. plan/DECISIONS.md — interfaces, algorithms, decision rules
4. plan/PLAN.md — steps S-000..S-033
5. plan/GATES.md, plan/ENVIRONMENT.md, plan/TRACEABILITY.md
6. tests/SPEC.md
7. research/claims.json, research/SOURCES.md, research/rounds/, research/spikes/
8. premortem/

## Environment
plan/ENVIRONMENT.md. Python 3.11 + per-OS locks (S-004); Wwise (user-installed, human-provided hosts). .NET only once for oracle generation in S-005 (development, never product). Node 22 only for the CI cross-check job.

## Running the frozen suite
Not yet frozen (order: S-004, S-005, S-003). After S-003: `pytest -q` and `sha256sum -c tests/FROZEN_MANIFEST.sha256`.

## Step list
See header of plan/PLAN.md.

## Human gates
G-000 scope acceptance · G-001 accuracy result · G-002 in-game acceptance (plan/GATES.md).

## Halt / deviation protocol
Follow decision rules R1–R11 and the Default rule in plan/DECISIONS.md. Log every deviation in DEVIATIONS.md.
Halt and write BLOCKED.md for anything touching frozen tests, security, data integrity, a public interface, or integrity.

## Integrity rule (verbatim)
No fabrication, cherry-picking, or manual alteration of data, test results, or figures. Every reported number is generated from committed results.
