# Research round 2 — 2026-09-24 (author; triggered by the request to drop .NET)

Question: can the goal be met without implementing anything in .NET?

1. Found 0x0L/rocksmith (Python, MIT, last commit 2021-06-07, d21b70b): `construct` definitions of the full SNG struct,
   PSARC reader/writer, SNG/TOC crypto. ~600 lines.
2. First check was self-consistency only (own dict → build → parse). It passed, but that says nothing about the real
   format. It also exposed a usage trap: `PSARC(crypto=True)` encrypts SNG entries itself, so pre-encrypted SNG
   bytes get double-encrypted.
3. S5 — real-file fidelity. All Rocksmith2014.NET oracle SNGs (raw, PC-encrypted, Mac-encrypted, 12–13 levels) parse
   and rebuild byte-identically; three real PC PSARCs parse, all SNGs inside rebuild identically, re-pack/re-parse is
   lossless. Repeated on Python 3.11 in the locked env: identical results. → C-001 and C-002 verified; C-022.
4. S6 — independent reader. psarcjs (Node) opens the Python-written archive and extracts an SNG identical to the
   reference archive's. → C-023.
5. Remaining non-.NET gaps sized from source (C-027): SNG conversion, BNK, manifest/HSAN, XBlock, aggregate graph,
   showlights, Wwise driver, loudness → ≈3.2k F# lines to port. Each gets an oracle test from the MIT fixture set (C-029).
6. Libraries: cryptography 50.0.1 CFB via `hazmat.decrepit` works (C-024); Pillow 12.3.0 writes DXT1/DXT5 DDS (C-025).
7. WEM: psarcjs's writer is an unfinished experiment; Wwise remains required (C-026, A-010).
8. Reference volume handling read from `Volume.fs`: volume = round(−16 − integrated LUFS, 1); audio not normalised.

Not done: game-load test (G-002); dataset records (S-001); XSD extraction (S-001).
