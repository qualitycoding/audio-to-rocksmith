"""Spike S5: does the pure-Python 0x0L/rocksmith library (MIT, commit d21b70b) read and
re-write REAL Rocksmith 2014 files bit-exactly?

Fixtures: MIT-licensed test files from Rocksmith2014.NET @ b87c9a3 (not committed here;
paths passed on the command line). Self-consistency (build->parse of our own dict) proves
nothing about format fidelity; this spike tests parse(real) and build(parse(real)) == real.

Usage: python run.py <Rocksmith2014.NET checkout> <0x0L/rocksmith checkout>
"""
import sys, json, hashlib, warnings, zlib
from io import BytesIO
warnings.filterwarnings("ignore")
RSNET, PYRS = sys.argv[1], sys.argv[2]
sys.path.insert(0, PYRS)
from rocksmith.psarc import PSARC
from rocksmith.sng import Song
from rocksmith.crypto import decrypt_sng, encrypt_sng, WIN_KEY, MAC_KEY

sha = lambda b: hashlib.sha256(b).hexdigest()[:16]
out = {"pyrocksmith_commit": "d21b70b926fca00c7da1409e4ccd488fefac247d",
       "rs2014net_commit": "b87c9a3afd31c40ade9685a9244e718e7581c0cb", "checks": {}}
def check(name, fn):
    try:
        out["checks"][name] = {"ok": True, **(fn() or {})}
    except Exception as e:
        out["checks"][name] = {"ok": False, "error": f"{type(e).__name__}: {e}"[:300]}

T = RSNET + "/tests/"

# 1. Raw, unencrypted SNG: parse, then rebuild and compare bytes
def sng_fidelity(path):
    raw = open(path, "rb").read()
    s = Song.parse(raw)
    rebuilt = Song.build(s)
    return {"bytes": len(raw), "levels": len(s.levels),
            "notes_max_level": len(s.levels[-1].notes) if s.levels else 0,
            "rebuild_identical": rebuilt == raw,
            "first_diff_offset": next((i for i,(a,b) in enumerate(zip(raw, rebuilt)) if a!=b), None)
                                  if rebuilt != raw else None}
check("unpacked.sng parse+rebuild", lambda: sng_fidelity(T+"Rocksmith2014.SNG.Tests/unpacked.sng"))

# 2. Encrypted PC / Mac SNG: decrypt with library keys and parse
def packed(path, key):
    dec = decrypt_sng(open(path, "rb").read(), key)
    s = Song.parse(dec)
    return {"decrypted_bytes": len(dec), "levels": len(s.levels), "rebuild_identical": Song.build(s) == dec}
check("packed_pc.sng decrypt+parse", lambda: packed(T+"Rocksmith2014.SNG.Tests/packed_pc.sng", WIN_KEY))
check("packed_mac.sng decrypt+parse", lambda: packed(T+"Rocksmith2014.SNG.Tests/packed_mac.sng", MAC_KEY))
check("instrumental.sng (Conversion tests) decrypt+parse", lambda: packed(T+"Rocksmith2014.Conversion.Tests/instrumental.sng", WIN_KEY))

# 3. Real PC PSARC: parse (TOC decrypt + SNG decrypt), list entries, re-pack, re-parse
def psarc(path):
    data = open(path, "rb").read()
    content = PSARC(True).parse_stream(BytesIO(data))
    entries = sorted(content)
    sngs = {k: Song.parse(v) for k, v in content.items() if k.endswith(".sng")}
    sng_info = {k: {"levels": len(s.levels), "max_level_notes": len(s.levels[-1].notes) if s.levels else 0,
                    "rebuild_identical": Song.build(s) == content[k]} for k, s in sngs.items()}
    buf = BytesIO(); PSARC(True).build_stream(content, buf)
    again = PSARC(True).parse_stream(BytesIO(buf.getvalue()))
    return {"bytes": len(data), "n_entries": len(entries), "entries": entries, "sng": sng_info,
            "repack_reparse_equal": again == content, "repacked_bytes": len(buf.getvalue())}
check("IntegrationTests test_p.psarc", lambda: psarc(T+"Rocksmith2014.IntegrationTests/psarc/test_p.psarc"))
check("PSARC.Tests test_p.psarc", lambda: psarc(T+"Rocksmith2014.PSARC.Tests/test_p.psarc"))
check("PSARC.Tests partially_compressed_test_p.psarc", lambda: psarc(T+"Rocksmith2014.PSARC.Tests/partially_compressed_test_p.psarc"))

print(json.dumps(out, indent=1))
