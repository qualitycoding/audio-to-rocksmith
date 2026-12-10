# BLOCKED — S-005 oracle generation (2026-12-11)

Status: S-005 BLOCKED(human). Cap reached: the agent iterated on harness
compile errors for 3 CI runs, which is the maximum set by D-029 item 2
(`plan/DECISIONS.md` line 631: "The agent iterates on harness compile errors
for at most 3 CI runs, then S-005 is BLOCKED(human)").

## What happened

| CI run | head | failure |
|---|---|---|
| 48655252734 | c69a435 | `gen_oracles.fsproj(9,10): error MSB4025` — an XML comment contained `--` (invalid XML). Fixed before run 2. |
| 48656148463 | 593d92b | `error NU1901/NU1902/NU1903 (Warning As Error)` — `Magick.NET-Q8-x64` 14.10.4, pinned by upstream Rocksmith2014.NET @ b87c9a3, carries many published advisories; the .NET 10 SDK NuGet audit raises them as errors during restore of the referenced upstream projects. |
| 48656505359 | 593d92b | same NU190x failure. The attempted fix (`<NuGetAudit>false</NuGetAudit>` + `<NoWarn>NU190x</NoWarn>` in `gen_oracles.fsproj`) does **not** flow to the referenced upstream projects' restore, so it changed nothing. |

The harness source (`Program.fs`) has therefore never been compiled; it is
unknown whether it has further compile errors.

## Root cause

The upstream projects set warnings-as-errors (upstream build props), and the
.NET 10 SDK's NuGet audit flags the deliberately pinned Magick.NET 14.10.4.
The pin itself is intentional and must not move (fixed-point oracles require
an exact upstream). Project-level properties in our `.fsproj` do not propagate
to referenced projects during restore.

## Known fix (needs your go-ahead; it spends a 4th CI run, over the cap)

Pass the properties on the command line so they apply to the whole restore
graph — a one-line change in `.github/workflows/oracles.yml`:

```bash
dotnet restore -p:NuGetAudit=false -p:TreatWarningsAsErrors=false
dotnet build  -c Release --no-restore -p:TreatWarningsAsErrors=false
```

## Options

1. **Raise the cap and run again** with the command-line fix (precedent:
   DEV-012..DEV-014 cap raises, each authorised by you).
2. **Switch oracle mode to `structural`** per D-020 (fully specified there;
   weakens A-003 and is stated in the README).
3. Any other decision you prefer.

DEVIATIONS.md carries no entry for the failed fix attempt: it was committed
with an honest message ("silence NuGet audit warnings...") and its
ineffectiveness is recorded here.
