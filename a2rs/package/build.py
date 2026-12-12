"""a2rs.package.build — package tree assembly (S-022, D-010).

Writes the PC package entries for ``project`` into ``out_dir`` (the unpacked
PSARC layout used by the oracles and by ``a2rs verify`` in S-024).  ``ids``
may be ``None`` to draw fresh bank ids (D-028 item 18); pass the oracle ids to
reproduce an oracle package byte-for-byte.
"""

from __future__ import annotations

import json
import secrets
import struct
import zlib
from pathlib import Path

from a2rs._vendor.rocksmith.sng import Song as _SongIO
from a2rs._vendor.rocksmith.crypto import WIN_KEY
from a2rs.sng import from_xml
from a2rs.types import BnkIds, Project

from . import appid, dds, graph, hsan, ids as ids_mod, manifest, showlights, toolkit, xblock
from .bnk import write as bnk_write

_SNG_MAGIC = struct.pack("<II", 74, 3)
_SNG_TRAILER = bytes(56)


def _save_packed(song, path: Path) -> None:
    from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

    plain = _SongIO.build(song)
    payload = struct.pack("<I", len(plain)) + zlib.compress(plain, zlib.Z_BEST_COMPRESSION)
    iv = secrets.token_bytes(16)
    enc = Cipher(algorithms.AES(WIN_KEY), modes.CTR(iv)).encryptor()
    path.write_bytes(_SNG_MAGIC + iv + enc.update(payload) + enc.finalize() + _SNG_TRAILER)


def _arrangement_name(arr) -> str:
    return "bass" if arr.route_mask == 4 else "lead"


def build(project: Project, out_dir: Path, ids: BnkIds | None = None) -> Path:
    """Write the package tree for ``project`` under ``out_dir``."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    key = project.meta.dlc_key.lower()
    name0 = _arrangement_name(project.arrangements[0])

    if ids is not None:
        bank_ids = ids
    else:
        bank_ids, _, _ = ids_mod.load_or_draw(out_dir / "work", project.meta.dlc_key)

    def put(rel: str, data: bytes) -> None:
        p = out_dir / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)

    # xblock
    put(f"gamexblocks/nsongs/{key}.xblock", xblock.create(project).encode("utf-8"))
    # aggregate graph
    put(f"{key}_aggregategraph.nt", graph.create(project).encode("utf-8"))
    # appid + toolkit version
    put("appid.appid", appid.create().encode("ascii"))
    put("toolkit.version", toolkit.create(project).encode("ascii"))
    # flatmodels
    res = Path(__file__).resolve().parent.parent / "_vendor" / "res"
    put("flatmodels/rs/rsenumerable_root.flat",
        (res / "rsenumerable_root.flat").read_bytes())
    put("flatmodels/rs/rsenumerable_song.flat",
        (res / "rsenumerable_song.flat").read_bytes())

    # audio
    put(f"audio/windows/song_{key}.bnk", bnk_write(project, bank_ids, "main"))
    put(f"audio/windows/song_{key}_preview.bnk", bnk_write(project, bank_ids, "preview"))

    def _wem_dest(file_id: int) -> str:
        return f"audio/windows/{file_id}.wem"

    put(_wem_dest(bank_ids.main.file_id), Path(project.wem_main).read_bytes())
    put(_wem_dest(bank_ids.preview.file_id), Path(project.wem_preview).read_bytes())

    # showlights (from the first arrangement; seed fixed for determinism here)
    put(f"songs/arr/{key}_showlights.xml",
        showlights.create(project.arrangements[0].xml, seed=0).encode("utf-8"))

    # arrangements: sng + manifest entries
    manifest_dir = f"manifests/songs_dlc_{key}"
    for arr in project.arrangements:
        name = _arrangement_name(arr)
        sng_path = out_dir / f"songs/bin/generic/{key}_{name}.sng"
        sng_path.parent.mkdir(parents=True, exist_ok=True)
        import xml.etree.ElementTree as ET
        _save_packed(from_xml(ET.parse(Path(arr.xml)).getroot()), sng_path)
        entry = manifest.create(project, arr)
        put(f"{manifest_dir}/{key}_{name}.json",
            (json.dumps(entry, indent=2, sort_keys=True) + "\n").encode("utf-8"))

    put(f"{manifest_dir}/songs_dlc_{key}.hsan",
        (json.dumps(hsan.create(project), indent=2, sort_keys=True) + "\n").encode("utf-8"))

    # cover art
    for size, data in dds.create_cover_art(project.meta.art).items():
        put(f"gfxassets/album_art/album_{key}_{size}.dds", data)

    # ids.json (work-dir record, D-010a)
    put("ids.json", (json.dumps({
        "main": bank_ids.main.__dict__,
        "preview": bank_ids.preview.__dict__,
        "dlc_key": project.meta.dlc_key,
    }, indent=2, sort_keys=True) + "\n").encode("utf-8"))

    return out_dir
