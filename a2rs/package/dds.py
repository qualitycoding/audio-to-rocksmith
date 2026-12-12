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


def _convert_fallback(source: Path, size: int) -> bytes:
    """Portable DXT1 encoder for hosts whose ImageMagick has no DDS delegate."""
    import struct

    import numpy as np
    from PIL import Image

    with Image.open(source) as image:
        rgb = np.asarray(image.convert("RGB").resize((size, size), Image.Resampling.LANCZOS), dtype=np.uint8)

    def colour565(pixel: np.ndarray) -> int:
        r, g, b = (int(v) for v in pixel)
        return ((r >> 3) << 11) | ((g >> 2) << 5) | (b >> 3)

    def expand565(value: int) -> np.ndarray:
        r, g, b = (value >> 11) & 31, (value >> 5) & 63, value & 31
        return np.array([(r << 3) | (r >> 2), (g << 2) | (g >> 4), (b << 3) | (b >> 2)], dtype=np.int16)

    blocks = bytearray()
    for y in range(0, size, 4):
        for x in range(0, size, 4):
            block = rgb[y:y + 4, x:x + 4].astype(np.int16)
            flat = block.reshape(-1, 3)
            lo, hi = flat.min(axis=0), flat.max(axis=0)
            c0, c1 = colour565(hi), colour565(lo)
            if c0 <= c1:
                c0, c1 = max(c1, 1), min(c0, 65534)
            p0, p1 = expand565(c0), expand565(c1)
            palette = np.stack((p0, p1, (2 * p0 + p1) // 3, (p0 + 2 * p1) // 3))
            indices = 0
            for i, pixel in enumerate(flat):
                index = int(np.argmin(np.sum((palette - pixel) ** 2, axis=1)))
                indices |= index << (2 * i)
            blocks.extend(struct.pack("<HHI", c0, c1, indices))

    header = struct.pack(
        "<4s31I", b"DDS ", 124, 0x00081007, size, size, len(blocks), 0, 1,
        *([0] * 11), 32, 0x4, int.from_bytes(b"DXT1", "little"), 0, 0, 0, 0, 0,
        0x1000, 0, 0, 0, 0,
    )
    return header + bytes(blocks)


def _convert(source: Path, size: int) -> bytes:
    magick = _find_magick()
    if magick is None:
        return _convert_fallback(source, size)
    with tempfile.NamedTemporaryFile(suffix=".dds", delete=False) as tmp:
        out = Path(tmp.name)
    try:
        proc = subprocess.run(
            magick + [str(source), "-define", "dds:compression=dxt1",
                      "-define", "dds:mipmaps=0", "-resize", f"{size}x{size}!",
                      str(out)],
            check=True, capture_output=True,
        )
        return out.read_bytes()
    except subprocess.CalledProcessError:
        return _convert_fallback(source, size)
    finally:
        out.unlink(missing_ok=True)


def create_cover_art(source: Path | None) -> dict[int, bytes]:
    """Return ``{size: dds_bytes}`` for the three cover art sizes."""
    if source is None:
        from PIL import Image

        with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp:
            placeholder = Path(tmp.name)
        Image.new("RGB", (1, 1), (32, 32, 32)).save(placeholder)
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
