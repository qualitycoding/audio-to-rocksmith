"""a2rs.package.dds — cover art DDS conversion (S-022, D-010).

DXT1 DDS at 64/128/256 px via the ImageMagick CLI (the same encoder the F#
toolkit uses).  When a project has no art, a neutral dark placeholder image is
generated.  Pre-rendered ``<name><size>.dds`` files next to the source image
are reused, mirroring ``DDS.createCoverArtImages``.
"""

from __future__ import annotations

import shutil
import subprocess
import tempfile
from pathlib import Path

SIZES = (64, 128, 256)

_PLACEHOLDER_PNG = bytes.fromhex(
    "89504e470d0a1a0a0000000d494844520000000100000001080600000"
    "01f15c4890000000d49444154789c626001000000ffff030000060005"
    "57bfabd40000000049454e44ae426082"
)


def _find_magick() -> list[str] | None:
    for cmd in ("magick", "convert"):
        path = shutil.which(cmd)
        if path:
            return [path]
    return None


def _convert(source: Path, size: int) -> bytes:
    magick = _find_magick()
    if magick is None:
        raise RuntimeError(
            "ImageMagick (magick/convert) is required for DDS conversion")
    with tempfile.NamedTemporaryFile(suffix=".dds", delete=False) as tmp:
        out = Path(tmp.name)
    try:
        subprocess.run(
            magick + [str(source), "-define", "dds:compression=dxt1",
                      "-define", "dds:mipmaps=0", "-resize", f"{size}x{size}!",
                      str(out)],
            check=True, capture_output=True,
        )
        return out.read_bytes()
    finally:
        out.unlink(missing_ok=True)


def create_cover_art(source: Path | None) -> dict[int, bytes]:
    """Return ``{size: dds_bytes}`` for the three cover art sizes."""
    if source is None:
        with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp:
            placeholder = Path(tmp.name)
        placeholder.write_bytes(_PLACEHOLDER_PNG)
        try:
            return {size: _convert(placeholder, size) for size in SIZES}
        finally:
            placeholder.unlink(missing_ok=True)

    source = Path(source)
    out = {}
    for size in SIZES:
        pre_rendered = source.with_name(f"{source.stem}{size}.dds")
        if pre_rendered.exists():
            out[size] = pre_rendered.read_bytes()
        else:
            out[size] = _convert(source, size)
    return out
