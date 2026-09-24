# Spike S5 — pure-Python library vs REAL Rocksmith files (2026-09-24)

Why: an earlier ad-hoc check (build a dict → Song.build → Song.parse) only proved the library is
self-consistent, which says nothing about whether its struct matches the real SNG format.
(Also found then: `PSARC(crypto=True).build_stream` encrypts SNG entries itself; passing an
already-encrypted SNG double-encrypts it. Always hand PSARC the raw SNG bytes.)

This spike parses and re-writes real files from Rocksmith2014.NET's MIT test suite (@ b87c9a3; hashes in
oracle_fixture_sha256.txt), using 0x0L/rocksmith @ d21b70b with construct 2.10.70, cryptography 50.0.1.

Run: `python run.py <Rocksmith2014.NET checkout> <0x0L/rocksmith checkout>` → result.json

Results (all checks ok)
- `unpacked.sng` (47 948 B, 12 levels): parse → build is **byte-identical**.
- `packed_pc.sng`, `packed_mac.sng`: decrypt with library keys, parse, rebuild byte-identical.
- `Conversion.Tests/instrumental.sng` (13 levels): decrypt, parse, rebuild byte-identical.
- Three real PC PSARCs: TOC decrypts, every entry decompresses, every SNG (lead, rhythm, bass, vocals)
  parses and rebuilds byte-identical; re-pack → re-parse gives identical content.
- Entry list of a complete PC song package recorded (verifies C-002).

Caveats
- Fixtures were produced by community tools (Rocksmith2014.NET / toolkit), not by Ubisoft.
- The library's README still lists "SNG missing fields"; on these fixtures no bytes are lost, so any
  missing semantics are field *meaning*, not layout.
- `cryptography` warns that CFB moves to `cryptography.hazmat.decrepit`; the decrepit import works on 50.0.1.
