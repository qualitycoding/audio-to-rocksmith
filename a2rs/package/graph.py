"""a2rs.package.graph — aggregate graph (NTriples) writer (S-022, D-010).

Python port of Rocksmith2014.NET ``AggregateGraph.create/serialize`` for the PC
platform.  Item order and line format match the F# original; UUID/LLID values
are random per run (pre-declared volatile in ``tests/oracle/volatile_fields.json``).
"""

from __future__ import annotations

import secrets
import uuid

from a2rs.types import Project

_LINE = '<urn:uuid:{uuid}> <http://emergent.net/aweb/1.0/{type}> "{value}".'


def _new_llid() -> str:
    """LLID = Guid(random int32, 0, 0, 8 zero bytes), matching GraphItem.newLLID."""
    return str(uuid.UUID(int=secrets.randbelow(2**31) << 96))


def _item(name, canonical, tags, rel_path, log_path=None, llid=None):
    return {
        "name": name,
        "canonical": canonical,
        "tags": tags,
        "rel_path": rel_path,
        "log_path": log_path,
        "llid": _new_llid() if llid else None,
        "uuid": str(uuid.uuid4()),
    }


def _arrangement_name(project: Project, route_mask: int) -> str:
    """Partitioner names: bass -> "bass", lead/rhythm -> "lead"/"rhythm"."""
    if route_mask == 4:
        return "bass"
    return "lead"


def _items(project: Project) -> list[dict]:
    dlc = project.meta.dlc_key.lower()
    items: list[dict] = []

    # xblock
    items.append(_item(
        dlc, "/gamexblocks/nsongs", ["emergent-world", "x-world"],
        f"/gamexblocks/nsongs/{dlc}.xblock"))

    # per-arrangement: showlights xml, manifest json, sng
    for arr in project.arrangements:
        name = f"{dlc}_{_arrangement_name(project, arr.route_mask)}"
        items.append(_item(
            f"{dlc}_showlights", "/songs/arr", ["application", "xml"],
            f"/songs/arr/{dlc}_showlights.xml",
            log_path=f"/songs/arr/{dlc}_showlights.xml", llid=True))
        items.append(_item(
            name, f"/manifests/songs_dlc_{dlc}", ["database", "json-db"],
            f"/manifests/songs_dlc_{dlc}/{name}.json"))
        items.append(_item(
            name, "/songs/bin/generic", ["application", "musicgame-song"],
            f"/songs/bin/generic/{name}.sng",
            log_path=f"/songs/bin/{name}.sng", llid=True))

    # hsan
    items.append(_item(
        f"songs_dlc_{dlc}", f"/manifests/songs_dlc_{dlc}",
        ["database", "hsan-db"],
        f"/manifests/songs_dlc_{dlc}/songs_dlc_{dlc}.hsan"))

    # album art DDS
    for size in (64, 128, 256):
        name = f"album_{dlc}_{size}"
        items.append(_item(
            name, "/gfxassets/album_art", ["dds", "image"],
            f"/gfxassets/album_art/{name}.dds",
            log_path=f"/gfxassets/album_art/{name}.dds", llid=True))

    # soundbanks
    for suffix in ("", "_preview"):
        name = f"song_{dlc}{suffix}"
        items.append(_item(
            name, "/audio/windows", ["audio", "wwise-sound-bank", "dx9"],
            f"/audio/windows/{name}.bnk",
            log_path=f"/audio/{name}.bnk", llid=True))

    return items


def create(project: Project) -> str:
    """Return the aggregate graph as NTriples text (LF newlines, no trailing blank line)."""
    blocks: list[str] = []
    for item in _items(project):
        lines = [
            _LINE.format(uuid=item["uuid"], type="tag", value=tag)
            for tag in item["tags"]
        ]
        lines.append(_LINE.format(uuid=item["uuid"], type="canonical",
                                  value=item["canonical"]))
        lines.append(_LINE.format(uuid=item["uuid"], type="name",
                                  value=item["name"]))
        if item["llid"] is not None:
            lines.append(_LINE.format(uuid=item["uuid"], type="llid",
                                      value=item["llid"]))
            lines.append(_LINE.format(uuid=item["uuid"], type="logpath",
                                      value=item["log_path"]))
        lines.append(_LINE.format(uuid=item["uuid"], type="relpath",
                                  value=item["rel_path"]))
        blocks.append("\n".join(lines))
    return "\ufeff" + "\n".join(blocks)
