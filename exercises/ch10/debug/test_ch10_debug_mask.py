"""Checks for the chapter 10 debugging scenario (broken_ch10_mask.py). They fail until the bug is fixed.

Run from the repository root:  python -m pytest -q exercises/ch10/debug
"""
import pytest  # noqa: F401

import broken_ch10_mask as MOD
import struct


def png_header(width, height, colour_type=6):
    """The first 33 bytes of a PNG file: signature and IHDR chunk. Enough for png_info; not a viewable image."""
    ihdr = struct.pack(">IIBBBBB", width, height, 8, colour_type, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + struct.pack(">I", 13) + b"IHDR" + ihdr + b"\x00\x00\x00\x00"


def test_square_mask_of_the_same_size_passes():
    assert MOD.check_edit_request("Add a red rain fly", [png_header(1024, 1024)], mask=png_header(1024, 1024)) == []


def test_portrait_mask_of_the_same_size_passes():
    assert MOD.check_edit_request("Add a red rain fly", [png_header(1024, 1536)], mask=png_header(1024, 1536)) == []


def test_a_real_size_mismatch_names_both_sizes_in_width_x_height():
    problems = MOD.check_edit_request("Add a red rain fly", [png_header(1024, 1536)], mask=png_header(1536, 1024))
    assert problems == ["mask is 1536x1024 but the image is 1024x1536"]
