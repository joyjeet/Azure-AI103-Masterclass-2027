"""Reproduce the chapter 10 debugging scenario with fixed_ch10_mask.py. Run from the repository root:
    python solutions/ch10/debug/reproduce_ch10_fixed.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "src" / "python"))

import fixed_ch10_mask as MOD  # noqa: E402

import struct


def png_header(width, height, colour_type=6):
    """The first 33 bytes of a PNG file: signature and IHDR chunk. Enough for png_info; not a viewable image."""
    ihdr = struct.pack(">IIBBBBB", width, height, 8, colour_type, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + struct.pack(">I", 13) + b"IHDR" + ihdr + b"\x00\x00\x00\x00"


print("square  :", MOD.check_edit_request("Add a red rain fly", [png_header(1024, 1024)], mask=png_header(1024, 1024)))
print("portrait:", MOD.check_edit_request("Add a red rain fly", [png_header(1024, 1536)], mask=png_header(1024, 1536)))
