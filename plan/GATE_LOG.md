# Gate log

## G-000 Scope acceptance — 2026-09-24

Question put to the human:
> Should I take that "Ok" as your G-000 answer, `proceed`, accepting all four points?
> 1. Wwise as the only proprietary dependency
> 2. Pure-Python packaging via ports (no .NET)
> 3. Python 3.11 only
> 4. A single difficulty level (no dynamic difficulty) in v1

Human answers (verbatim, in order): "Ok", then "Yes".

Decision recorded: **proceed**, no changes.
- A-010 accepted (Wwise, user-installed, not redistributed)
- A-003 accepted (vendored 0x0L/rocksmith + Python ports of Rocksmith2014.NET; no .NET)
- A-013 accepted (Python 3.11)
- A-015 accepted (flat DD in v1)

Next step: S-001.

## G-000 re-opened — 2026-12-03
The independent review (S-002) found that two premises of the G-000 answer were false: A-003's "oracle-tested against MIT fixtures" (C-029 refuted) and the honesty of the SC-4 benchmark (C-033). G-000 must be answered again; options are in the header of plan/PLAN.md.

## G-000 re-decision — 2026-12-03

Questions put to the human (multiple choice, after the S-002 independent review):
1. "How should the packaging code be checked for correctness, now that no exact XML→SNG oracle exists?"
   Answer: **Generate oracles once** — run Rocksmith2014.NET once on a developer machine to build reference
   SNG/BNK/package files from our own XML and commit them. .NET is development-only; the tool stays pure Python.
2. "How should guitar transcription accuracy (SC-4) be measured, given basic-pitch was trained on GuitarSet?"
   Answer: **Find clean dataset** — research a guitar dataset outside basic-pitch's training data; report GuitarSet only
   as an in-training upper bound meanwhile.

The earlier G-000 answers (Wwise, Python 3.11, flat DD, pure-Python runtime packaging) stand.
Next: S-002 continues — apply these decisions and the agent-fixable findings, then re-run the independent review.


## 2026-12-04 — S-002 cap decision
BLOCKED.md options: human answered "Sixth run" (option 2). Cap raised to 6 (DEV-011).
