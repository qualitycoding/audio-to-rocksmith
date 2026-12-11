# tools/gen_oracles — dev-only oracle generator harness (D-020, S-005)

Runs the real **Rocksmith2014.NET** (MIT, `refs/` at `b87c9a3`) once, in CI,
on *our* inputs, and emits the reference outputs under `tests/oracle/` (via the
CI artifact; this tool never writes under `tests/` itself).

- **SNG oracles** — `ConvertInstrumental.xmlToSng` applied directly to every
  oracle XML; output `sng/<case>.sng` (packed binary) + `sng/<case>.txt` (`%A`
  plaintext for human review).
- **Package oracles** — `PackageBuilder` with `GenerateDD=false`,
  `ApplyImprovements=false`, `ForcePhraseCreation=false`,
  `BuilderVersion="a2rs-oracle"`, `Author="a2rs"`, `SaveDebugFiles=true`;
  each case must be a **fixed point** of `setupInstrumental` (the debug XML
  must semantically equal the normalised input), then the PC package is
  unpacked to `package/<case>/`.

Usage (from the repo root, after `bash scripts/fetch_refs.sh`):

```bash
python3 tests/fixtures/make_stub_wem.py tests/fixtures/generated/stub_42.48.wem
python3 tests/fixtures/make_oracle_xml.py
cd tools/gen_oracles
dotnet restore            # first run only; commit the produced packages.lock.json
dotnet build -c Release
A2RS_REPO_ROOT=$PWD/../.. A2RS_OUT=/tmp/oracle-run-1 dotnet run -c Release --no-build
```

Determinism notes:

- `LastConversionDateTime` is wall-clock by construction upstream
  (XmlToSng.fs:256) and pre-declared volatile; the harness pins it to `""`
  in every emitted SNG (direct or inside packages) so oracle bytes are
  reproducible. Tests must treat the field as volatile.
- Chord-note table ID ORDER in multi-level arrangements varies between
  processes because upstream converts levels with `Array.Parallel.map`
  (ConvertInstrumental.fs:173) and assigns IDs from a shared accumulator in
  race-dependent order. `diff_runs.py` canonicalises this (sorted chord
  tables + ChordId remapping) and requires semantic equality; recorded as
  volatile only with human authorisation (D-020).
- Local-only workaround: this sandbox cannot load Magick.NET's native
  library, so `python3 tests/fixtures/make_cover_dds.py` pre-bakes the three
  `cover_oracle{64,128,256}.dds` files that upstream's `createCoverArtImages`
  would otherwise produce (DDS.fs:50-57). These files are git-ignored; CI
  converts the PNG with the pinned Magick.NET and never sees them.

Safety (D-020): development-only, run in CI (a disposable VM), exact .NET
10.0.x SDK (recorded in `tests/oracle/GENERATOR.md` by S-005b), x64 host
(Magick.NET). Never commit `refs/` or `tests/oracle/` content produced
elsewhere; the only committed pieces are this harness, the generator inputs
(`tests/fixtures/make_oracle_xml.py`, `make_stub_wem.py`, per-case
`project.json`) and the hashes (`ORACLE_MANIFEST.sha256`).

`extract_ids.py` parses the generated `.bnk` files (DIDX/HIRC) into per-case
`ids.json` (D-023 item 6). `diff_runs.py` compares two fresh-process runs
(>= 61 s apart) and fails on any difference outside the pre-declared volatile
set (D-020).
