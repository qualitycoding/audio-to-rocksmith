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

