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

---

# Mechanical reference check — pass 2 (S-002, against commit 28fb673)

Run 2026-12-03 by a fresh-context Haiku agent. Recorded verbatim.

1. MC-201 .checkpoints/state.json:18-19: research claim counts do not match research/claims.json. State says corroborated 11 and single-source 2. The file has corroborated 10 (C-003, C-009, C-012, C-014, C-015, C-024, C-025, C-026, C-033, C-035) and single-source 3 (C-007, C-016, C-036). Verified 19, refuted 2, unverified 3 and the total of 37 match.
2. MC-202 plan/PLAN.md:64 and .checkpoints/state.json:38: the S-001 done-when says only C-028 and the corroborated claims remain below "verified" among load-bearing claims. C-037 is load-bearing and "unverified" (claims.json), so it is not covered by that statement. premortem/RISK_REGISTER.md R-133 also says C-037 stays unverified.
3. MC-203 tests/SPEC.md:72 with plan/PLAN.md:273: T-051 is listed as evidence of S-019 and asserts package content equality, which needs packages built by S-022. S-019 does not depend on S-022. Forward dependency.
4. MC-204 plan/PLAN.md:239 and :241: S-017 lists `a2rs/_vendor/res/default_tone_*.json` as an input. S-017's own action 1 creates those files, so no ancestor step creates them.
5. MC-205 plan/DECISIONS.md:383 (R10) and :345 (D-019): both direct the implementer to record findings in THIRD_PARTY.md during S-023. THIRD_PARTY.md is created only by S-032, which is not an ancestor of S-023.
6. MC-206 plan/PLAN.md:357 (S-024 audit job), tests/SPEC.md:75 (T-054) and plan/DECISIONS.md:380 (R7): the audit job and T-054 accept waivers recorded in SECURITY.md, which is created only by S-032, not an ancestor of S-024.
7. MC-207 plan/DECISIONS.md:99 and plan/PLAN.md:287: PATCHES.md is named without a path. S-020's declared outputs are only `a2rs/_vendor/rocksmith/**`.
8. MC-208 tests/SPEC.md:57 and :59: `Song.parse` and `Song.build` are not in the D-002 or D-011 tables (vendored-library APIs; also `PSARC(crypto=True).build_stream` at plan/DECISIONS.md:215).
9. MC-209 plan/PLAN.md:226: the `--final` flag is defined only in D-012 (plan/DECISIONS.md:260). It is absent from the D-011 CLI table.
10. MC-210 plan/PLAN.md:136 and plan/TRACEABILITY.md:19: the range "T-001..T-077" expands to 24 IDs that are not defined in tests/SPEC.md (T-004..T-009, T-033..T-039, T-044..T-049, T-055..T-059). The defined set is 53 tests.
11. MC-211 plan/PLAN.md:220 versus :28: S-010's "Depends on" line includes S-004, but the "Step list at a glance" entry does not. No cycle.
12. MC-212 plan/PROTOCOL.md:26: "Gaps (S-005..S-009 reserved ...)" conflicts with S-005, a defined step. The reserved range should start at S-006.
13. MC-213 plan/PROTOCOL.md:31-32: the sentence about the CDLC-enabling mod is duplicated; line 32 begins with an orphaned fragment.
14. MC-214 plan/TRACEABILITY.md:7-16: SC-1..SC-4 and NFR-1..NFR-6 are used throughout but no file defines them.
15. MC-215 .checkpoints/state.json:35: the entry for "S-000" is a string, not the `{"status": ...}` object required by plan/PROTOCOL.md:42.

Total: 15
