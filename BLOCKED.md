# RESOLVED (option 2 chosen 2026-12-04, run 6 under way) — was BLOCKED — S-002 independent review did not converge within the five-run cap

## Step
S-002 Independent pre-mortem and cold read (plan v3.5).

## What failed (command + output)
Run 5 (the last permitted): `premortem/round-10-independent.md` = 0 Critical / 4 High / 4 Medium / 6 Low; `plan/COLD_READ_PASS5.md` = 26 items (1 blocking, 11 major, 14 minor); `plan/MECHANICAL_CHECK_PASS5.md` = 26 failures (19 distinct defects). S-002 done-when (0 open Critical/High, cold read 0 items, mechanical 0 failures) is not met.

## Evidence
Each run found fewer blocking problems but new ones: pre-mortem Highs 6 → 3 → 4 across runs 3–5; cold-read items 33 → 40 → 26; mechanical failures 71 → 23 → 26. The v3.5 amendments (plan/DECISIONS.md D-025) apply a text fix for every run-5 finding. None of them has been independently confirmed. The run-5 findings were all fixable by editing the plan; none needed a new human decision.

## Options
1. **Accept on human review.** The human (or a reviewer they name) reads D-025 against the run-5 reports and signs off; record in plan/GATE_LOG.md; tag `plan-frozen`.
2. **Authorise a sixth independent run** (and, if needed, more), accepting that each run so far has found new defects of decreasing severity. Update the cap in PROTOCOL.md and DEVIATIONS.md.
3. **Freeze now and accept the residual risk:** start S-003 and rely on the Test Challenge Rule, S-003's pre-freeze spike S14 and the human-run S-005 to expose the remaining defects before the freeze.

## Recommended option
Option 2 with one run: the v3.5 edits are mechanical and a single further run is cheap compared with a frozen test that cannot pass.
