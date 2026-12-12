"""a2rs.package.build — package tree + PSARC assembly (S-022/S-024, D-010).

Writes the PC package entries for ``project`` into ``out_dir`` (the unpacked
PSARC layout used by the oracles and by ``a2rs verify``) and assembles
``<dlc_key>_p.psarc`` with the vendored writer (D-003).  ``ids`` may be
``None`` to draw fresh bank ids (D-028 item 18); pass the oracle ids to
reproduce an oracle package byte-for-byte.  Returns the PSARC path.
"""

from __future__ import annotations

import json
from pathlib import Path

from a2rs._vendor.rocksmith.sng import Song as _SongIO
from a2rs._vendor.rocksmith.crypto import WIN_KEY
from a2rs.sng import from_xml
from a2rs.types import BnkIds, Project

from . import appid, dds, graph, hsan, ids as ids_mod, manifest, showlights, toolkit, xblock
from .bnk import write as bnk_write



def _save_packed(song, path: Path) -> None:
    from a2rs._vendor.rocksmith.crypto import encrypt_sng

    path.write_bytes(encrypt_sng(_SongIO.build(song), WIN_KEY))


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
    # flatmodels (development checkouts may use the materialised vendor cache;
    # installed builds and explicit A2RS_ASSET_DIR resolve through assets.path).
    import os

    from a2rs import assets

    res = Path(__file__).resolve().parent.parent / "_vendor" / "res"

    def runtime_asset(name: str) -> bytes:
        local = res / name
        if not os.environ.get("A2RS_ASSET_DIR") and local.is_file():
            return local.read_bytes()
        return assets.path(name).read_bytes()

    put("flatmodels/rs/rsenumerable_root.flat", runtime_asset("rsenumerable_root.flat"))
    put("flatmodels/rs/rsenumerable_song.flat", runtime_asset("rsenumerable_song.flat"))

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
    raw_sngs: dict[str, bytes] = {}
    for arr in project.arrangements:
        name = _arrangement_name(arr)
        sng_rel = f"songs/bin/generic/{key}_{name}.sng"
        sng_path = out_dir / sng_rel
        sng_path.parent.mkdir(parents=True, exist_ok=True)
        import xml.etree.ElementTree as ET
        container = from_xml(ET.parse(Path(arr.xml)).getroot())
        _save_packed(container, sng_path)
        # PSARC SNG entries are the raw container bytes (D-003: the writer
        # encrypts them itself; pre-encrypting would double-encrypt).
        raw_sngs[sng_rel] = _SongIO.build(container)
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

    # assemble the PSARC (vendored writer, D-003)
    from a2rs._vendor.rocksmith.psarc import _PSARC

    content: dict[str, bytes] = {}
    for f in sorted(out_dir.rglob("*")):
        if not f.is_file() or f.name.endswith("_p.psarc"):
            continue
        rel = f.relative_to(out_dir).as_posix()
        if rel == "ids.json" or rel.startswith("work/"):
            continue
        content[rel] = f.read_bytes()
    content.update(raw_sngs)
    psarc_path = out_dir / f"{key}_p.psarc"
    with psarc_path.open("wb") as fh:
        _PSARC(True).build_stream(content, fh)

    return psarc_path
