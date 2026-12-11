# S6 follow-up — check.js dry-run layer finding (S-003, D-028 item 8)

Date: 2026-12-11. Environment: Node v20.20.2 (CI uses Node 22), psarcjs 1.3.2,
`npm install --ignore-scripts`, `imagemagick-native` stubbed as `module.exports = {}`
(native build fails on modern Node; the DDS code path is unused here).

## Layer finding

`tools/crosscheck/check.js` initially followed the S6 spike's comment
(`extractFile(i, out, true)` = "decrypt SNG"). The third psarcjs argument is in fact a
**lossy to-string flag**: `writeFile(outfile, data.toString('utf-8'))` decodes the
binary SNG as UTF-8 and re-encodes it, expanding invalid sequences to U+FFFD
(extracted 12 494 bytes vs 10 527 raw; every extraction starts `efbfbd`).

The raw layer returned by `extractFile(i, out)` (default `tostring=false`) is the
decrypted SNG plaintext Buffer produced by psarcjs's `readFile` (AES-CTR decrypt of
the entry). That layer **byte-matches** the pyrocksmith layer
(`PSARC(True).parse_stream` → `entry.data`): sha256 prefix `438f769345e51dbc` for
`testtest_lead.sng` in `psarc_test_p` on both sides.

`check.js` was adjusted before the freeze (as D-027 item 3 allows) to compare in this
raw layer; S-024 writes `crosscheck/<case>.sng.expected` with the vendored reader in
the same layer.

## Dry-run result (D-028 item 8)

Input: `tests/fixtures/rsnet/tests/Rocksmith2014.PSARC.Tests/test_p.psarc`;
expected SNG: decrypted+inflated with the upstream reader in `refs/rocksmith`;
`entries.json`: psarcjs listing (24 entries, no placeholders, WEM names normalised by
check.js on both sides).

- `node tools/crosscheck/check.js ref.psarc expected_lead.sng entries.json --sub key=testtest --sub arr=lead` → **exit 0** (`check.js: OK (24 entries, songs/bin/generic/testtest_lead.sng byte-identical)`)
- one byte of the expected SNG flipped → **exit 1**

Note: this reference archive keeps its SNGs under `songs/bin/generic/`; check.js picks
the entry by basename suffix `/<key>_<arr>.sng` so both layouts work.

## Setup quirks recorded for S-024's crosscheck.yml

1. `binary-parser` is a git dependency of psarcjs; with `--ignore-scripts` its
   `prepare`/`build` (tsc) never runs and the package ships **without `dist/`**.
   Working setup: clone `https://github.com/psarcjs-forks/binary-parser`, `npm install`
   (runs `npm run build` = tsc), copy `dist/` into `node_modules/binary-parser/`.
   S-024 must do the same in CI (or cache a prebuilt tarball).
2. `check.js` accepts `--sub` in both conventional forms: `--sub key=value`
   (two argv elements) and `"--sub key=value"` (one element).
