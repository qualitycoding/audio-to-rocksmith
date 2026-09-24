const { PSARC } = require('psarcjs/dist/psarc'); const { SNG } = require('psarcjs/dist/song2014');
const fs = require('fs'), os = require('os'), path = require('path');
(async () => {
  const res = {};
  for (const [label, f] of [["reference", "/home/claude/rs.net/tests/Rocksmith2014.PSARC.Tests/test_p.psarc"],
                            ["python_repacked", "/tmp/py_repacked_p.psarc"]]) {
    try {
      const p = new PSARC(f); await p.parse();
      const files = p.getFiles();
      const i = files.findIndex(x => x.endsWith("testtest_lead.sng"));
      const out = path.join(os.tmpdir(), label + "_lead.sng");
      await p.extractFile(i, out, true);            // true = decrypt SNG
      let sngInfo = null;
      try { const s = new SNG(out); await s.parse(); sngInfo = { levels: s.sng.levels.length, notes: s.sng.levels[s.sng.levels.length-1].notes.length }; }
      catch (e) { sngInfo = { error: String(e).slice(0,200) }; }
      res[label] = { ok: true, n_files: files.length, lead_sng: sngInfo, sha_of_decrypted_lead: require('crypto').createHash('sha256').update(fs.readFileSync(out)).digest('hex').slice(0,16) };
    } catch (e) { res[label] = { ok: false, error: String(e).slice(0,300) }; }
  }
  console.log(JSON.stringify(res, null, 1));
})();
