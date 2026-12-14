"""DEBUGGING EXERCISE, chapter 10: a deliberately broken copy of solutions/ch10/edit_request.py.

One line of `check_edit_request` (or the lines around it) differs from the checked solution. Do not use this
file as a reference. Read exercises/ch10/DEBUGGING.md, reproduce the symptom, fix the bug in this file,
then run from the repository root:  python -m pytest -q exercises/ch10/debug
Offline only: standard library and the course helpers. No Azure call.
"""
from trailhead_ai.ch10_image_request import JPEG_SIGNATURE, PNG_SIGNATURE, png_info

MAX_INPUT_IMAGES = 16


def check_edit_request(prompt: str, images: list[bytes], mask: bytes | None = None, n: int = 1) -> list[str]:
    """Return the problems of an edit request as a list of messages. An empty list means "send it"."""
    problems = []
    if not prompt.strip():
        problems.append("prompt is required")
    if not 1 <= len(images) <= MAX_INPUT_IMAGES:
        problems.append("send 1 to 16 input images")
    for position, image in enumerate(images, start=1):
        if not image.startswith((PNG_SIGNATURE, JPEG_SIGNATURE)):
            problems.append(f"image {position} must be a PNG or JPG file")
    if not 1 <= n <= 10:
        problems.append("n must be between 1 and 10")
    if mask is None:
        return problems
    if not mask.startswith(PNG_SIGNATURE):
        problems.append("mask must be a PNG file")
        return problems
    mask_height, mask_width, has_alpha = png_info(mask)
    if not has_alpha:
        problems.append("mask has no alpha channel")
    if not images or not images[0].startswith(PNG_SIGNATURE):
        problems.append("with a mask, the first image must be a PNG")
        return problems
    width, height, _ = png_info(images[0])
    if (mask_width, mask_height) != (width, height):
        problems.append(f"mask is {mask_width}x{mask_height} but the image is {width}x{height}")
    return problems
