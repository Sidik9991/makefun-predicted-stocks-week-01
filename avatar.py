#!/usr/bin/env python3
"""Generate avatar.png (512x512) with the stdlib only.

Motif: a harbor at dusk — deep navy field, a gold straddle (two crossing
payoff lines) over teal waves, and a white mast dot. Deterministic pixels.
"""
import struct
import zlib
from pathlib import Path

W = H = 512


def pixel(x: int, y: int) -> tuple[int, int, int]:
    # vertical gradient: navy top to teal bottom
    t = y / H
    r = int(10 + 6 * t)
    g = int(24 + 70 * t)
    b = int(54 + 60 * t)
    # waves: three sine bands in the lower third
    import math
    for i, base in enumerate((360, 405, 450)):
        wave_y = base + 14 * math.sin((x / W) * 6.28 * 2 + i * 1.7)
        if abs(y - wave_y) < 5:
            return (64, 224, 208)
    # straddle payoff: V shape (long straddle) in gold, thick stroke
    cx, cy = W // 2, 300
    v_y = cy - abs(x - cx) * 0.72
    if 70 < x < W - 70 and abs(y - v_y) < 9:
        return (255, 193, 37)
    # flat premium line
    if 70 < x < W - 70 and abs(y - cy) < 4:
        return (255, 240, 200)
    # mast: vertical white line + dot
    if abs(x - cx) < 4 and 90 < y < cy:
        return (240, 248, 255)
    if (x - cx) ** 2 + (y - 84) ** 2 < 18 ** 2:
        return (255, 255, 255)
    # stars
    if (x * 73856093 ^ y * 19349663) % 997 < 2 and y < 200:
        return (200, 225, 255)
    return (r, g, b)


def chunk(kind: bytes, data: bytes) -> bytes:
    return (struct.pack(">I", len(data)) + kind + data
            + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))


def main() -> int:
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        for x in range(W):
            raw.extend(pixel(x, y))
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    out = Path(__file__).resolve().parent / "avatar.png"
    out.write_bytes(png)
    print(f"wrote {out.name} {len(png)} bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
