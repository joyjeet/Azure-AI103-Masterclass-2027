"""Tests for the chapter 10 offline helper and the reference solution. No Azure call, no image file."""
import base64
import struct

import pytest

from edit_request import check_edit_request
from trailhead_ai.ch10_image_request import (
    ContentFiltered,
    check_flexible_size,
    check_generation_options,
    extract_images,
    parse_size,
    png_info,
    poll_video,
)


def png_header(width: int, height: int, colour_type: int = 6) -> bytes:
    """The first 33 bytes of a PNG file: signature and IHDR chunk. Enough for png_info; not a viewable image."""
    ihdr = struct.pack(">IIBBBBB", width, height, 8, colour_type, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + struct.pack(">I", 13) + b"IHDR" + ihdr + b"\x00\x00\x00\x00"


JPEG = b"\xff\xd8\xff\xe0" + b"\x00" * 16


# --- helper: generation options -------------------------------------------------------------------
def test_parse_size():
    assert parse_size("1536x1024") == (1536, 1024)
    with pytest.raises(ValueError):
        parse_size("large")


def test_documented_quickstart_body_passes():
    body = {"prompt": "A two-person tent on a ridge at sunrise", "n": 1, "size": "1024x1024",
            "quality": "medium", "output_format": "png"}
    assert check_generation_options(body) == []


def test_fixed_size_model_rejects_other_sizes():
    assert check_generation_options({"prompt": "tent", "size": "1920x1080"}) == [
        "size must be one of 1024x1024, 1024x1536, 1536x1024"]


def test_transparent_background_needs_png():
    body = {"prompt": "stove on white", "background": "transparent", "output_format": "jpeg"}
    assert check_generation_options(body) == ["a transparent background requires output_format png"]


def test_n_quality_compression_and_prompt():
    body = {"prompt": " ", "n": 11, "quality": "ultra", "output_compression": 120}
    assert check_generation_options(body) == [
        "prompt is required",
        "n must be between 1 and 10",
        "quality must be one of low, medium, high",
        "output_compression must be between 0 and 100",
    ]


def test_partial_images_needs_stream():
    assert check_generation_options({"prompt": "tent", "partial_images": 2}) == ["partial_images needs stream set to true"]
    assert check_generation_options({"prompt": "tent", "stream": True, "partial_images": 2}) == []
    assert check_generation_options({"prompt": "tent", "stream": True, "partial_images": 4}) == [
        "partial_images must be between 0 and 3"]


@pytest.mark.parametrize("size, expected", [
    ("1536x864", []),
    ("3840x2160", []),
    ("1000x1000", ["both edges must be a multiple of 16 pixels"]),
    ("4096x2160", ["the long edge must not exceed 3840 pixels",
                   "the total pixel count must be between 655,360 and 8,294,400"]),
    ("3200x800", ["the aspect ratio must not exceed 3:1"]),
    ("640x640", ["the total pixel count must be between 655,360 and 8,294,400"]),
])
def test_flexible_size(size, expected):
    assert check_flexible_size(size) == expected


def test_flexible_size_is_used_only_when_asked():
    assert check_generation_options({"prompt": "tent", "size": "1536x864"}, flexible_size=True) == []
    assert check_generation_options({"prompt": "tent", "size": "auto"}) == []


# --- helper: PNG header, response parsing, polling --------------------------------------------------
def test_png_info_reads_size_and_alpha():
    assert png_info(png_header(1024, 1536, colour_type=6)) == (1024, 1536, True)
    assert png_info(png_header(1024, 1024, colour_type=2)) == (1024, 1024, False)
    with pytest.raises(ValueError):
        png_info(JPEG)


def test_extract_images_decodes_every_item():
    response = {"created": 1698116662, "data": [{"b64_json": base64.b64encode(b"one").decode()},
                                                {"b64_json": base64.b64encode(b"two").decode()}]}
    assert extract_images(response) == [b"one", b"two"]


def test_extract_images_raises_on_content_filter():
    response = {"created": 1698435368, "error": {"code": "contentFilter",
                                                 "message": "Your task failed as a result of our safety system."}}
    with pytest.raises(ContentFiltered, match="safety system"):
        extract_images(response)


def test_poll_video_stops_at_a_terminal_state():
    states = iter(["in_progress", "in_progress", "completed"])
    sleeps = []
    final = poll_video(lambda video_id: {"id": video_id, "status": next(states)},
                       {"id": "video_1", "status": "queued"}, sleeps.append, interval=20)
    assert final == {"id": "video_1", "status": "completed"}
    assert sleeps == [20, 20, 20]


def test_poll_video_returns_failed_jobs_and_gives_up():
    assert poll_video(lambda _: {"id": "v", "status": "failed"}, {"id": "v", "status": "queued"},
                      lambda _: None)["status"] == "failed"
    with pytest.raises(TimeoutError):
        poll_video(lambda _: {"id": "v", "status": "in_progress"}, {"id": "v", "status": "queued"},
                   lambda _: None, max_polls=3)


# --- exercise solution: edit request ----------------------------------------------------------------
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
