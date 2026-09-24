# Human gates (development)

| Gate | When | Implementer provides | Human options |
|---|---|---|---|
| **G-000** Scope acceptance | Before S-001 | plan/REVIEW.md, A-003, A-010, A-013, A-015 | `proceed` (accept Wwise exception, pure-Python packaging via ports, Py 3.11, flat DD) · `proceed-with-changes: <text>` · `stop` |
| **G-001** Accuracy result | After S-010 | `results/benchmark.json` (held-out F1 per instrument, P/R, string agreement, provenance), 5 random held-out piano-rolls per instrument (seeded) | `proceed` · `iterate: <direction>` (returns to S-010 with a new research spike; held-out split is then burned → new held-out = GuitarSet player 04 minus the two mis-timed excerpts (58), recorded in DEVIATIONS.md) · `stop` |
| **G-002** In-game acceptance | After S-030 | 3 PSARCs (guitar fixture, bass fixture, one user-chosen real stem), `verify` reports, loading instructions (copy to `Rocksmith2014/dlc/`, CDLC enabler installed) | Per song: loads Y/N, single-level (flat DD) arrangement usable Y/N, chart synced to audio within ~1 beat Y/N, playable Y/N → `proceed` (tag release candidate) · `fix: <notes>` · `stop` |

Runtime review for end users is a CLI feature (`--review`, D-013), not a gate.
