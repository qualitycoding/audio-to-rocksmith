# Spike S6 — independent reader cross-check (2026-09-24)

Question: is a PSARC **written** by the pure-Python library readable by a *different* implementation?

Method
1. Python (0x0L/rocksmith @ d21b70b): parse Rocksmith2014.NET fixture `tests/Rocksmith2014.PSARC.Tests/test_p.psarc`
   (sha256 dea18f52…), re-pack it with encryption to `/tmp/py_repacked_p.psarc`.
2. Node 22 + psarcjs 1.3.2 (independent JS implementation, installed with `--ignore-scripts`):
   open both the reference and the Python-written archive, list files, extract+decrypt `testtest_lead.sng`.
   Spike-only hack: `imagemagick-native` (DDS code path, unused here) was stubbed with `module.exports = {}`
   because its native build fails on Node 22.

Result (result.json)
- Both archives open; both list 24 files.
- The decrypted lead SNG extracted from the Python-written archive is **byte-identical** (sha256 prefix 9acb0e2ace88659c)
  to the one extracted from the reference archive.
- psarcjs's SNG *parser* was not exercised (wrong export name in the spike: "SNG is not a constructor");
  SNG structure fidelity is covered by S5 instead.

Conclusion: Python-written PSARC containers + SNG encryption are readable by a second, independent implementation.
This is still not proof the game accepts them (that is G-002).
