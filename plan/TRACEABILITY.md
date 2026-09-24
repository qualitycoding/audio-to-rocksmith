# Traceability (v3)

| Req | Statement | Tests | Steps | Gate |
|---|---|---|---|---|
| SC-1 | One command produces a PSARC from a guitar or bass stem | T-001, T-002, T-023, T-025 | S-011..S-024, S-030 | — |
| SC-2 | PSARC loads in RS2014 Remastered PC | T-020, T-026, T-060..T-063, T-065..T-068, T-073, T-074 (proxies) | S-020..S-024, S-030 | G-002 |
| SC-3 | Chart aligned with audio | T-017, T-064 (proxy) | S-013, S-030 | G-002 |
| SC-4 | Transcription accuracy target F1 ≥ 0.70 (offline) | T-023 (synthetic), T-040..T-043 | S-010 | G-001 |
| NFR-1 | < 30 min / 4 GB per 4-min song, 4 threads | T-070 | S-032 | — |
| NFR-2 | Deterministic, provenance recorded | T-071, T-072 | S-011 | — |
| NFR-3 | Safe local file handling | T-002, T-052, T-053, T-054 | S-011, S-032 | — |
| NFR-4 | Playable fingering | T-010..T-016 | S-016 | G-002 |
| NFR-5 | Resumable | T-024, T-051 | S-019 | — |
| NFR-6 | No .NET dependency (v3 request) | T-065, T-067 (run with no .NET on PATH in CI) | S-020..S-024 | G-000 |

Every T-### above maps to a requirement; T-003, T-019, T-021, T-022, T-030..T-032, T-050, T-069 map to decisions
D-002, D-007, D-009, D-019 supporting SC-1/NFR-4.
