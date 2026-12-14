"""Offline checks for image and video generation requests (chapter 10).

Nothing here calls Azure. The rules are the documented ones on
https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/dall-e (page updated 2026-11-24) and
https://learn.microsoft.com/en-us/azure/foundry/openai/concepts/video-generation (page updated 2026-11-24).
Limits change: read the pages again before you rely on a number.
"""
from __future__ import annotations

import base64
import struct

FIXED_SIZES = ("1024x1024", "1024x1536", "1536x1024")
QUALITIES = ("low", "medium", "high")  # the 3-value list only; rejects the 2.5 models' xhigh, max, auto
OUTPUT_FORMATS = ("png", "jpeg")
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
JPEG_SIGNATURE = b"\xff\xd8"
VIDEO_TERMINAL_STATES = ("completed", "failed", "cancelled")


class ContentFiltered(Exception):
    """The service answered with error.code contentFilter instead of an image."""


def parse_size(size: str) -> tuple[int, int]:
    """Turn "1536x1024" into (1536, 1024)."""
    width, sep, height = size.lower().partition("x")
    if not sep or not width.isdigit() or not height.isdigit():
        raise ValueError(f"size must look like WIDTHxHEIGHT, got {size!r}")
    return int(width), int(height)


def check_flexible_size(size: str) -> list[str]:
    """Problems with a custom size, for models that accept arbitrary resolutions."""
    width, height = parse_size(size)
    problems = []
    if width % 16 or height % 16:
        problems.append("both edges must be a multiple of 16 pixels")
    if max(width, height) > 3840:
        problems.append("the long edge must not exceed 3840 pixels")
    if max(width, height) > 3 * min(width, height):
        problems.append("the aspect ratio must not exceed 3:1")
    if not 655_360 <= width * height <= 8_294_400:
        problems.append("the total pixel count must be between 655,360 and 8,294,400")
    return problems


def check_generation_options(options: dict, flexible_size: bool = False) -> list[str]:
    """Return the problems in an image generation request body (an empty list means it passes)."""
    problems = []
    if not str(options.get("prompt", "")).strip():
        problems.append("prompt is required")
    size = options.get("size", "auto")
    if size != "auto":
        if flexible_size:
            problems += check_flexible_size(size)
        elif size not in FIXED_SIZES:
            problems.append(f"size must be one of {', '.join(FIXED_SIZES)}")
    if not 1 <= options.get("n", 1) <= 10:
        problems.append("n must be between 1 and 10")
    if options.get("quality", "high") not in QUALITIES:
        problems.append(f"quality must be one of {', '.join(QUALITIES)}")
    output_format = str(options.get("output_format", "png")).lower()
    if output_format not in OUTPUT_FORMATS:
        problems.append("output_format must be png or jpeg")
    if not 0 <= options.get("output_compression", 100) <= 100:
        problems.append("output_compression must be between 0 and 100")
    if options.get("background") == "transparent" and output_format != "png":
        problems.append("a transparent background requires output_format png")
    if "partial_images" in options:
        if not options.get("stream"):
            problems.append("partial_images needs stream set to true")
        if not 0 <= options["partial_images"] <= 3:
            problems.append("partial_images must be between 0 and 3")
    return problems


def png_info(data: bytes) -> tuple[int, int, bool]:
    """Read width, height and "has an alpha channel" from the IHDR chunk of a PNG file."""
    if data[:8] != PNG_SIGNATURE or data[12:16] != b"IHDR" or len(data) < 26:
        raise ValueError("not a PNG file")
    width, height, _bit_depth, colour_type = struct.unpack(">IIBB", data[16:26])
    return width, height, colour_type in (4, 6)


def extract_images(response: dict) -> list[bytes]:
    """Decode every b64_json item of an Images API response; raise ContentFiltered when it was blocked."""
    error = response.get("error")
    if error:
        if error.get("code") == "contentFilter":
            raise ContentFiltered(error.get("message", ""))
        raise RuntimeError(f"{error.get('code')}: {error.get('message')}")
    return [base64.b64decode(item["b64_json"]) for item in response.get("data", [])]


def poll_video(retrieve, video: dict, sleep, interval: float = 20, max_polls: int = 30) -> dict:
    """Ask for the job status until it is terminal. `retrieve(video_id)` and `sleep(seconds)` are injected."""
    polls = 0
    while video["status"] not in VIDEO_TERMINAL_STATES:
        if polls >= max_polls:
            raise TimeoutError(f"video {video['id']} is still {video['status']} after {polls} polls")
        sleep(interval)
        video = retrieve(video["id"])
        polls += 1
    return video
