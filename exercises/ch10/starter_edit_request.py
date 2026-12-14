"""Chapter 10 exercise (starter): check an image edit request before it is sent.

Finish `check_edit_request`. Run the tests beside this file until they pass:
    python -m pytest -q exercises/ch10
Standard library only. Use the helpers imported below; do not call Azure.
"""
from trailhead_ai.ch10_image_request import JPEG_SIGNATURE, PNG_SIGNATURE, png_info  # noqa: F401

MAX_INPUT_IMAGES = 16


def check_edit_request(prompt: str, images: list[bytes], mask: bytes | None = None, n: int = 1) -> list[str]:
    """Return the problems of an edit request as a list of messages. An empty list means "send it".

    Rules (see README.md for the documented wording behind each one):
    1. `prompt` must not be empty                      -> "prompt is required"
    2. 1 to 16 input images                            -> "send 1 to 16 input images"
    3. every input image is a PNG or JPG file          -> "image 2 must be a PNG or JPG file" (1-based position)
    4. `n` is between 1 and 10                         -> "n must be between 1 and 10"
    5. a mask must be a PNG file                       -> "mask must be a PNG file"
    6. a mask needs an alpha channel                   -> "mask has no alpha channel"
    7. a mask has the dimensions of the first image    -> "mask is 512x512 but the image is 1024x1024"
       (Trailhead rule: with a mask, the first image must be a PNG so the sizes can be compared
                                                        -> "with a mask, the first image must be a PNG")
    Rules 6 and 7 are only checked when rule 5 passed. Report the problems in the order of the rules.
    """
    raise NotImplementedError("write check_edit_request")
