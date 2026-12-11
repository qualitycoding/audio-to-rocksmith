# Vendored dependencies (D-024 item 26)

## rocksmith/ — 0x0L/rocksmith (pyrocksmith), upstream commit d21b70b926fca00c7da1409e4ccd488fefac247d (MIT)

Vendored files (only what `crypto.py`/`psarc.py`/`sng.py` import) plus the
upstream LICENSE:

| file | sha256 (vendored) |
|---|---|
| crypto.py | ab2c2efde99cff99a29351783812335d6994b494bf3c4c5d5425f3b74b1ce056 (patched) |
| psarc.py | ab379421adbb7bfd5be461db72e447eefaee963da609660e1cf832df686c60f9 (facade) |
| sng.py | 30b9795c6d29c805b46acb998b410e9880985687ca5eb2ce546a139bff63c975 (facade) |

Upstream (pre-patch) hashes: crypto c0e17c89…, psarc cc5f998d…, sng 84233251…

`vendored_rocksmith_commit` = `d21b70b926fca00c7da1409e4ccd488fefac247d`
(read by `a2rs.provenance`, D-014).

Patches relative to upstream are listed in `a2rs/_vendor/PATCHES.md`.
Any behaviour change requires an oracle test first (R1).
