# Patches applied to vendored code (D-003)

## 1. crypto.py — CFB import path (cryptography >= 42)

`cryptography.hazmat.primitives.ciphers.modes.CFB` is deprecated and emits
`CryptographyDeprecationWarning` at use, which breaks the scoped warning check
in T-065 (crypto imported under `-W error::CryptographyDeprecationWarning`).

Patch: import `CFB` from `cryptography.hazmat.decrepit.ciphers.modes` with a
fallback to the legacy path; `modes.CFB(...)` replaced by `CFB(...)`.
`CTR` is not deprecated and is imported directly from
`cryptography.hazmat.primitives.ciphers.modes` (no functional change).

## 2. sng.py / psarc.py — a2rs facades (additive, no upstream behaviour change)

- `Song` class wrapping the vendored `_Song` construct struct: transparent
  decrypt/verify/re-encrypt so `Song.parse(raw) -> Song.build -> raw` is byte
  identical for unpacked, packed_pc and packed_mac SNGs (T-065). Carries the
  original header/IV/key/ciphertext/trailer in the Container under `_a2rs_enc`.
- `PSARC` class wrapping the vendored `_PSARC` construct: path-based
  `PSARC(path)` with `file_names()`, `read(name)` and `repack(dest)` (T-065).
