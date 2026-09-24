# Risk register (author rounds 1 and 1b — independent rounds pending, S-002)

| ID | Description | Lens | Sev | Lik | Root cause / trace | Mitigation | Status |
|---|---|---|---|---|---|---|---|
| R-001 | Packages pass automated verify but fail in-game | technical | High | Med | C-008 unverified; ported generators (S-021, S-022) | G-002 (3 songs), R3 DLC Builder diff, oracle tests T-065..T-074 | mitigated |
| R-002 | basic-pitch TF pin strands users on Python 3.11 | supply chain | Medium | High | C-011 | A-013 documented; CI matrix S-004; ONNX evaluation deferred | residual |
| R-003 | Wwise unavailable/changes; Linux via Wine flaky | supply chain | High | Med | A-010, C-015 | `--audio-wem` bypass, MIT WEM fixture for CI, D-015 fallback, T-050 | mitigated |
| R-004 | Benchmark not reproducible | reproducibility | Medium | Med | TF nondeterminism, dataset versions | D-014, env vars, T-071, dataset DOIs (S-001) | mitigated |
| R-005 | Held-out contamination | integrity | High | Low | S-010 | T-040 tuning-log check, G-001 burn rule | mitigated |
| R-006 | Slakh bass is synthetic → overstates real bass accuracy | invalid assumption | Medium | High | C-021 | Report as synthetic in G-001; real bass stem in G-002 | residual |
| R-007 | Real stems with effects/distortion transcribe poorly (F1 below target) | numerical validity | Medium | High | GuitarSet is clean acoustic | Documented limitation; `--review` mode; G-001 decision | residual |
| R-008 | Beat tracking wrong on rubato/odd meter → chart drifts | technical | Medium | Med | C-017 refuted; C-031 synthetic only | Strategy D (local snap, handles ±4 % drift); local-IBI unsteadiness warning; overrides; GuitarSet beat metric (report-only) | residual |
| R-009 | Frozen tests depend on still-unverified schema | integrity | High | Med | C-008 | Freeze only after S-001 extracts schema (S-003 depends on S-001 via S-002) | mitigated |
| R-010 | Plaintext GitHub token pasted in chat is reused | security | Low | High | planning session | Revoke token; use a fine-grained, repo-scoped, short-expiry token | open (human) |
| R-011 | Vendored pyrocksmith is unmaintained (last commit 2021); hidden format bug | supply chain | High | Low | C-022 | Vendored + pinned; T-065 bit-exact on real fixtures; S6 independent cross-read; R1 patch rule | mitigated |
| R-012 | Semantic error in ported SNG converter (flags, hashes, iteration links) that the game rejects | technical | High | Med | D-016 | T-067 field-for-field oracle on a 13-level real SNG; R9 bisection | mitigated |
| R-013 | Flat-DD packages load but feel wrong / are rejected | technical | Medium | Low | C-028, A-015 | G-002 explicit flat-DD check; DD port listed as v2 candidate | residual |
| R-014 | `cryptography` removes CFB from its old import path | supply chain | Medium | High | C-024 | Vendored patch imports from `hazmat.decrepit`; T-065 runs with `-W error` | mitigated |
| R-015 | Port effort (≈3.2k F# lines) overruns | operational | Medium | Med | C-027 | Oracle-first, section-by-section porting (S-021 checkpoints per SNG section); v2 .NET design kept as fallback | residual |
| R-016 | Slakh bass evaluation needs a 104.3 GB download | operational | Medium | High | C-021 | Stream-extract only test-split bass stems/MIDI/metadata; download time outside the compute budget; if impossible → evaluate bass on BabySlakh and label as indicative only (G-001 decides) | residual |
| R-017 | Reference oracle package is a 2021 DLC Builder build with DD; the ported 2026 code may legitimately differ | technical | Medium | Med | C-030 | T-074 narrowed to key sets + project-derived values; T-066/T-073 exact only for DD-independent entries; mismatches explained from F# git history before any fix | mitigated |
