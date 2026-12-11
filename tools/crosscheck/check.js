// FROZEN — see tests/FROZEN_MANIFEST.sha256 — do not edit (Test Challenge Rule)
// T-068 cross-check driver (D-027 item 3, D-026 item 13).
//
// Usage: node tools/crosscheck/check.js <psarc> <expected.sng> <entries.json> [--sub name=value]...
//
// Exit 0 on match, 1 on mismatch. Checks, with psarcjs 1.3.2 as the independent reader:
//   1. the PSARC entry list equals entries.json after substituting every placeholder
//      (--sub name=value, one per <name> token occurring in entries.json);
//   2. the decrypted SNG plaintext that psarcjs extractFile(i, out) yields (raw
//      Buffer layer; the third psarcjs argument is a lossy to-string flag, NOT a
//      decrypt switch - see research/spikes/S6-psarcjs-crosscheck/LAYER.md) is
//      byte-identical to <expected.sng>.
// The SNG entry is songs/bin/<key>_<arr>.sng when the key/arr subs are supplied,
// else the archive's single .sng entry.

const fs = require('fs');
const path = require('path');
const crypto = require('crypto');

function fail(msg) {
  console.error(`check.js: FAIL: ${msg}`);
  process.exit(1);
}

async function main() {
  const [psarcPath, expectedPath, entriesPath, ...rest] = process.argv.slice(2);
  if (!psarcPath || !expectedPath || !entriesPath) {
    fail('usage: node check.js <psarc> <expected.sng> <entries.json> [--sub name=value]...');
  }
  const subs = {};
  for (let i = 0; i < rest.length; i++) {
    let kv = null;
    if (rest[i] === '--sub') kv = rest[++i];
    else if (rest[i].startsWith('--sub ')) kv = rest[i].slice(6);
    else fail(`bad argument: ${rest[i]}`);
    const m = kv && kv.match(/^([^=]+)=(.*)$/);
    if (!m) fail(`bad --sub argument: ${kv}`);
    subs[m[1]] = m[2];
  }

  const expected = JSON.parse(fs.readFileSync(entriesPath, 'utf8'));
  for (const token of expected.entries.join(' ').match(/<[a-z]+>/g) || []) {
    const name = token.slice(1, -1);
    if (!(name in subs)) fail(`missing --sub for placeholder <${name}>`);
  }
  const normWem = (f) =>
    f.replace(/^audio\/windows\/\d+\.wem$/, 'audio/windows/<fileid>.wem');
  const expectedEntries = expected.entries.map((e) =>
    normWem(e.replace(/<[a-z]+>/g, (t) => subs[t.slice(1, -1)]))
  );

  let PSARC;
  try {
    ({ PSARC } = require('psarcjs/dist/psarc'));
  } catch (e) {
    fail(`psarcjs not loadable: ${e.message}`);
  }
  const arc = new PSARC(psarcPath);
  await arc.parse();
  const files = arc.getFiles();

  const norm = new Set(
    files.map((f) => (f.startsWith('audio/windows/') && f.endsWith('.wem') ? 'audio/windows/<fileid>.wem' : f))
  );
  const want = new Set(expectedEntries);
  const missing = [...want].filter((e) => !norm.has(e));
  const extra = [...norm].filter((e) => !want.has(e));
  if (missing.length || extra.length) {
    fail(`entry set mismatch: missing=${JSON.stringify(missing)} extra=${JSON.stringify(extra)}`);
  }

  let sngName;
  if ('key' in subs && 'arr' in subs) {
    const want = `/${subs.key}_${subs.arr}.sng`;
    const matches = files.filter((f) => f.endsWith(want));
    if (matches.length !== 1) fail(`cannot pick SNG entry for ${want}: ${JSON.stringify(matches)}`);
    sngName = matches[0];
  } else {
    const sngs = files.filter((f) => f.endsWith('.sng'));
    if (sngs.length !== 1) fail(`cannot pick SNG entry among: ${JSON.stringify(sngs)}`);
    sngName = sngs[0];
  }
  const idx = files.indexOf(sngName);
  if (idx < 0) fail(`entry not found: ${sngName}`);
  const out = path.join(require('os').tmpdir(), `check_${process.pid}.sng`);
  await arc.extractFile(idx, out); // raw decrypted SNG Buffer layer (see LAYER.md)
  const gotSha = crypto.createHash('sha256').update(fs.readFileSync(out)).digest('hex');
  const wantSha = crypto.createHash('sha256').update(fs.readFileSync(expectedPath)).digest('hex');
  fs.unlinkSync(out);
  if (gotSha !== wantSha) {
    fail(`SNG payload differs: got ${gotSha.slice(0, 16)} want ${wantSha.slice(0, 16)}`);
  }
  console.log(`check.js: OK (${files.length} entries, ${sngName} byte-identical)`);
  process.exit(0);
}

main().catch((e) => fail(String(e && e.stack ? e.stack : e)));
