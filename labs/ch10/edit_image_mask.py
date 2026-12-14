# NOT YET RUN: written from the documentation on 2026-12-14; no Azure resource was used. Run and capture during production.
# Follows: https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/dall-e
#          (REST quickstart, edit call, and section "Call the image edit API"; page updated 2026-11-24)
# Resources: the image model deployment of generate_image.py; labs/ch10/out/tent_1.png from that script; a mask
#            labs/ch10/out/tent_mask.png that you paint yourself (same size, the area to change fully transparent).
# Cost class: low: cents per edit at medium quality.
# Clean-up: delete the image model deployment when you finish the chapter; delete labs/ch10/out/ locally.
"""Inpaint one region of the generated tent photo: the mask marks the sky, the prompt says what to put there."""
import base64
import os
import sys
from pathlib import Path

import requests
from azure.identity import DefaultAzureCredential

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src" / "python"))   # so `python labs/ch10/...` finds trailhead_ai
from trailhead_ai.ch10_image_request import ContentFiltered, extract_images, png_info

endpoint = os.environ["AZURE_OPENAI_ENDPOINT"].rstrip("/")
deployment = os.environ["IMAGE_DEPLOYMENT_NAME"]
api_version = os.environ.get("OPENAI_API_VERSION", "2025-04-01-preview")   # "or later version" on the page

out_dir = Path(__file__).parent / "out"
image_path, mask_path = out_dir / "tent_1.png", out_dir / "tent_mask.png"

image_width, image_height, _ = png_info(image_path.read_bytes())
mask_width, mask_height, mask_has_alpha = png_info(mask_path.read_bytes())
if (image_width, image_height) != (mask_width, mask_height) or not mask_has_alpha:
    raise SystemExit("The mask must be a PNG of the same size as the image, with an alpha channel.")

token = DefaultAzureCredential().get_token("https://ai.azure.com/.default")
edit_url = f"{endpoint}/openai/deployments/{deployment}/images/edits?api-version={api_version}"
edit_body = {                       # sent as multipart/form-data, not JSON
    "prompt": "Replace the sky with dramatic storm clouds. Keep the tent and the ground unchanged.",
    "n": 1,
    "size": "1536x1024",
    "quality": "medium",
}
with image_path.open("rb") as image_file, mask_path.open("rb") as mask_file:
    files = {
        "image": (image_path.name, image_file, "image/png"),
        "mask": (mask_path.name, mask_file, "image/png"),   # transparent pixels = the area the model may change
    }
    response = requests.post(edit_url, headers={"Authorization": f"Bearer {token.token}"},
                             data=edit_body, files=files, timeout=180)

try:
    edited = extract_images(response.json())
except ContentFiltered as blocked:
    raise SystemExit(f"Blocked by the content filter: {blocked}")
for index, data in enumerate(edited, start=1):
    path = out_dir / f"tent_storm_{index}.png"
    path.write_bytes(data)
    print("saved", path)
