# Mechanical reference check — pass 1 (S-002)

Run 2026-12-03 by a fresh-context Haiku agent. Recorded verbatim.

1. MC-001 plan/PLAN.md:331: S-023 lists `a2rs/_vendor/wwise_templates/` as an input, but its only producer is S-023 itself (PLAN.md:336). No earlier step creates it.
2. MC-002 plan/PLAN.md:314 (also tests/SPEC.md:49): T-065 and T-074 rely on oracle fixtures (packed_pc/packed_mac SNGs, the IntegrationTests `test_p.psarc`) that S-003's copy list (research/spikes/S5-pyrocksmith-real-fixtures/oracle_fixture_sha256.txt) does not contain, so S-003 never creates them.
3. MC-003 plan/DECISIONS.md:67: "kept as fallback F1 in REVIEW.md" points to nothing. REVIEW.md:8 defines F1 as the integrity-violations finding, and no fallback entry is labelled F1.
4. MC-004 plan/PLAN.md:138-139: S-010 depends on S-011, which appears later in PLAN.md (forward reference). S-010 also uses `a2rs.transcribe`, which S-012 implements (PLAN.md:168), but S-010 does not depend on S-012.
5. MC-005 plan/PLAN.md:311: S-022 uses pyloudnorm (PLAN.md:317), which S-004 adds to the lock (PLAN.md:124). S-022 depends only on S-020 and S-021, so S-004 is not an ancestor.
6. MC-006 plan/TRACEABILITY.md:1-17: T-018 appears in no row or mapping note, although S-013 provides its evidence (PLAN.md:192).
7. MC-007 plan/PLAN.md:108 (also :112): `pytest -q` runs in S-003, but pytest is only added through requirements-dev.lock in S-004 (PLAN.md:124). plan/ENVIRONMENT.md:16 lists pytest and pip-audit as dev-only additions with no install command.
8. MC-008 .checkpoints/state.json:15: `"rounds": 5`, but research/rounds/ holds only round-1.md to round-3.md. DEV-001 (DEVIATIONS.md:3-6) says rounds 4 and 5 were run, but no log file exists for them.

Total: 8

External references (exempt, not checked for existence): datasets (GuitarSet, Slakh2100, `test/*/metadata.yaml`); `out/`, `work/`; `.venv/` (ENVIRONMENT.md:12); `0x0L/rocksmith`; upstream Rocksmith2014.NET paths (`src/Rocksmith2014.Conversion/*.fs`, `Rocksmith2014.Audio/Wwise/Wwise.fs`, `Rocksmith2014.Conversion.Tests/instrumental.xml`, `IntegrationTests/psarc/test_p.psarc`, `DLCProject/*`, `Manifest/AttributesCreation.fs`, `AggregateGraph/*.fs`, `XBlock.fs`, `Audio/Volume/*.fs`, `audio/windows/song_integrationtest.bnk`, `gamexblocks/nsongs/integrationtest.xblock`, `songs/arr/*.xml`); Wwise project internals (`Originals/SFX/Audio.wav`, `.cache/Windows/SFX`, `Template.wproj`); game path `Rocksmith2014/dlc/`; runtime-only `BLOCKED.md` (HANDOFF.md:35, DECISIONS.md:205); historical `tools/rs-pack` (REVIEW.md:37, deleted).
