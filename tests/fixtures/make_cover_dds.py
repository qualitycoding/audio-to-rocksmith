# FROZEN — see tests/FROZEN_MANIFEST.sha256 — do not edit (Test Challenge Rule)
"""Bake cover_oracle{64,128,256}.dds for LOCAL harness validation only.

Rocksmith2014.NET's createCoverArtImages reuses pre-converted
"<base><size>.dds" files next to the album art instead of invoking
Magick.NET (DDS.fs:50-57). The sandbox cannot load Magick's native library
(ld.so relocation assert), so for local end-to-end validation we provide
solid-colour DXT1 DDS files. They are git-ignored and MUST NOT be committed:
CI converts the PNG with the pinned Magick.NET 14.10.4 (deterministic), and
the committed oracles come from CI. Stdlib only.
"""
import struct
import sys
from pathlib import Path

RGB = (64, 128, 192)  # matches cover_oracle.png


def dxt1_solid(size: int, rgb: tuple[int, int, int]) -> bytes:
    r, g, b = (rgb[0] >> 3, rgb[1] >> 2, rgb[2] >> 3)
    c = (r << 11) | (g << 5) | b
    block = struct.pack("<HHI", c, c, 0)  # c0 == c1, all indices 0
    return block * ((size // 4) * (size // 4))


def dds(size: int, rgb: tuple[int, int, int]) -> bytes:
    header = struct.pack(
        "<7I 11I I I 4s 5I 5I",
        124,                  # dwSize
        0x0002100F,           # flags: CAPS|HEIGHT|WIDTH|PIXELFORMAT|LINEARSIZE
        size,                 # height
        size,                 # width
        size * size // 2,     # linear size (DXT1)
        0,                    # depth
        0,                    # mipmaps
        *([0] * 11),          # reserved1
        32, 0x4, b"DXT1",     # pixel format: size, FOURCC flag, fourcc
        0, 0, 0, 0, 0,        # rgb bit count + r/g/b/a masks
        0x1000,               # caps = TEXTURE
        0, 0, 0,              # caps2-4
        0,                    # reserved2
    )
    return b"DDS " + header + dxt1_solid(size, rgb)


def main() -> int:
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent / "generated"
    out.mkdir(parents=True, exist_ok=True)
    for size in (64, 128, 256):
        p = out / f"cover_oracle{size}.dds"
        p.write_bytes(dds(size, RGB))
        print(f"wrote {p}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
