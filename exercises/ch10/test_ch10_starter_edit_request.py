"""Tests for the chapter 10 starter. They fail until you finish check_edit_request in starter_edit_request.py."""
import struct

from starter_edit_request import check_edit_request


def png_header(width: int, height: int, colour_type: int = 6) -> bytes:
    """The first 33 bytes of a PNG file: signature and IHDR chunk. Enough for png_info; not a viewable image."""
    ihdr = struct.pack(">IIBBBBB", width, height, 8, colour_type, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + struct.pack(">I", 13) + b"IHDR" + ihdr + b"\x00\x00\x00\x00"


JPEG = b"\xff\xd8\xff\xe0" + b"\x00" * 16


def test_edit_without_mask_passes():
    assert check_edit_request("Add a red rain cover", [png_header(1024, 1024)]) == []
    assert check_edit_request("Add a red rain cover", [JPEG]) == []


def test_edit_with_matching_mask_passes():
    image, mask = png_header(1024, 1024, colour_type=2), png_header(1024, 1024, colour_type=6)
    assert check_edit_request("Replace the background with a pine forest", [image], mask) == []


def test_mask_of_another_size_is_reported():
    image, mask = png_header(1024, 1024), png_header(512, 512)
    assert check_edit_request("Replace the sky", [image], mask) == ["mask is 512x512 but the image is 1024x1024"]


def test_mask_without_alpha_is_reported():
    image, mask = png_header(1024, 1024), png_header(1024, 1024, colour_type=2)
    assert check_edit_request("Replace the sky", [image], mask) == ["mask has no alpha channel"]


def test_jpeg_mask_stops_the_mask_checks():
    assert check_edit_request("Replace the sky", [png_header(1024, 1024)], JPEG) == ["mask must be a PNG file"]


def test_mask_with_a_jpeg_image_cannot_be_compared():
    assert check_edit_request("Replace the sky", [JPEG], png_header(1024, 1024)) == [
        "with a mask, the first image must be a PNG"]


def test_problems_come_in_rule_order():
    images = [png_header(1024, 1024), b"GIF89a"] + [JPEG] * 15
    assert check_edit_request("", images, png_header(512, 512, colour_type=2), n=0) == [
        "prompt is required",
        "send 1 to 16 input images",
        "image 2 must be a PNG or JPG file",
        "n must be between 1 and 10",
        "mask has no alpha channel",
        "mask is 512x512 but the image is 1024x1024",
    ]


def test_no_images():
    assert check_edit_request("Add a tent", []) == ["send 1 to 16 input images"]
