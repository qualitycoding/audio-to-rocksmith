# Traceability (v3.3)

Status column: `planned` until the evidence exists; S-033 requires `met` (or an explicit human waiver) on every row.

| Req | Statement | Tests | Steps | Gate | Status |
|---|---|---|---|---|---|
| SC-1 | One command produces a PSARC from a guitar or bass stem | T-001, T-002, T-023, T-025, T-076 | S-011..S-024, S-030 | G-002 (real Wwise host) | planned |
| SC-2 | PSARC loads in RS2014 Remastered PC | T-020, T-026, T-060..T-067, T-073..T-075, T-077 (proxies), T-068 | S-017, S-020..S-025, S-030 | G-002 | planned |
| SC-3 | Chart aligned with audio | T-017, T-027, T-063, T-064 (proxies) | S-013, S-018, S-024, S-030 | G-002 | planned |
| SC-4 | Transcription accuracy target F1 >= 0.70 (offline: EGSet12 guitar held-out, Slakh synthetic bass; GuitarSet in-training upper bound) | T-023 (synthetic), T-040..T-043 | S-010, S-018 | G-001 | planned |
| NFR-1 | < 30 min / 4 GB per 4-min song, 4 threads | T-070 | S-032 | — | planned |
| NFR-2 | Deterministic transcription/arrangement, provenance recorded; packages intentionally non-deterministic (D-010a) | T-071, T-072, T-051 | S-011, S-018, S-019 | — | planned |
| NFR-3 | Safe local file handling | T-002, T-052, T-053, T-054 | S-011, S-019, S-024, S-032 | — | planned |
| NFR-4 | Playable fingering | T-010..T-016, T-019 | S-014, S-016 | G-002 | planned |
| NFR-5 | Resumable | T-024, T-051, T-078 | S-019, S-025 | — | planned |
| NFR-6 | No .NET at runtime or in product CI (.NET only to generate oracles once, A-018) | T-065, T-067 run behind a failing `dotnet` shim in CI (static no-dotnet check on Windows; D-028 11) | S-020..S-024 | G-000 | planned |

Test → decision mapping for tests not tied to a requirement above: T-003 (D-002), T-018 (D-006), T-021/T-022/T-028/T-029 (D-009/D-009a), T-030..T-032 (D-007), T-050 (D-019), T-061..T-062 (C-002, C-001), T-069 (D-019).
Every defined test in tests/SPEC.md (T-001..T-078, lettered variants included; a bare `T-053`/`T-072` means all its variants) appears in one of the two tables.
