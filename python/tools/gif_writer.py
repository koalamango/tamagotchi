"""Writes looping GIFs from palette-indexed pixels, using only the standard library."""

import struct
from pathlib import Path

PALETTE_SIZE = 128
MIN_CODE_SIZE = 7
CLEAR_CODE = 128
END_CODE = 129
# Clearing the code table this often keeps every code 8 bits wide, so no compressor is needed.
PIXELS_PER_CLEAR = 120
MAX_BLOCK_SIZE = 255


def write_gif(path: Path, width: int, height: int, palette: list, frames: list) -> None:
    """Frames are (pixels, duration in milliseconds). The palette holds 0xRRGGBB values."""
    if len(palette) > PALETTE_SIZE:
        raise ValueError("The palette is too large")
    colours = palette + [0] * (PALETTE_SIZE - len(palette))
    parts = [
        b"GIF89a" + struct.pack("<HHBBB", width, height, 0xF6, 0, 0),
        b"".join(rgb.to_bytes(3, "big") for rgb in colours),
        b"\x21\xff\x0bNETSCAPE2.0\x03\x01\x00\x00\x00",  # Loop forever.
    ]
    for pixels, duration_ms in frames:
        parts.append(b"\x21\xf9\x04\x00" + struct.pack("<HBB", duration_ms // 10, 0, 0))
        parts.append(b"\x2c" + struct.pack("<HHHHB", 0, 0, width, height, 0))
        parts.append(_encode(bytes(pixels)))
    path.write_bytes(b"".join(parts) + b"\x3b")


def _encode(pixels):
    codes = bytearray()
    for start in range(0, len(pixels), PIXELS_PER_CLEAR):
        codes.append(CLEAR_CODE)
        codes += pixels[start : start + PIXELS_PER_CLEAR]
    codes.append(END_CODE)

    blocks = bytearray([MIN_CODE_SIZE])
    for start in range(0, len(codes), MAX_BLOCK_SIZE):
        block = codes[start : start + MAX_BLOCK_SIZE]
        blocks.append(len(block))
        blocks += block
    return bytes(blocks) + b"\x00"
