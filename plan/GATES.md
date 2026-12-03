# Human gates (development)

| Gate | When | Implementer provides | Human options |
|---|---|---|---|
| **G-000** Scope acceptance | Before S-001 | plan/REVIEW.md, A-003, A-010, A-013, A-015, A-017, A-018, A-019 (re-decided 2026-12-03) | `proceed` (accept Wwise exception, pure-Python runtime packaging via ports with dev-only generated oracles, Py 3.11, flat DD, EGSet12 guitar benchmark) · `proceed-with-changes: <text>` · `stop` |
| **G-001** Accuracy result | After S-010 | `results/benchmark.json` (EGSet12 guitar and Slakh bass F1 with bootstrap CI, GuitarSet in-training upper bound, P/R, string agreement, run counts, provenance), 5 random held-out piano-rolls per instrument (seeded) | `proceed` · `ship-with-documented-accuracy` · `iterate: <direction>` (returns to S-010 with a new research spike; EGSet12 is not replaced, later results are labelled "second look" with the run count, D-012) · `stop` |
| **G-002** In-game acceptance | After S-030 | BWV0573 package (audio matches the chart) built by S-030; commands for the human to build the synthetic guitar/bass and their own real stem with Wwise on their host; `verify` reports; Wwise self-test output; loading instructions (PROTOCOL.md: copy to `Rocksmith2014/dlc/`, CDLC enabler named and versioned in GATE_LOG.md) | Per song: loads Y/N, single-level (flat DD) arrangement usable Y/N, chart synced to audio within ~1 beat Y/N, playable Y/N → `proceed` (tag release candidate) · `fix: <notes>` (R3, max 3 rounds) · `stop` |

Runtime review for end users is a CLI feature (`--review`, D-013), not a gate.
