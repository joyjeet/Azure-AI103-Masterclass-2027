# NOT YET RUN: written from the documentation on 2026-12-14; no Azure resource was used. Run and capture during production.
# Follows: https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/dall-e
#          (sections "Call the image generation API", "Streaming" and "Specify API options"; page updated 2026-11-24)
# Resources: a Microsoft Foundry (Azure OpenAI) resource with a deployed GPT-image series model; your account needs a
#            data-plane role on the resource (the page names Cognitive Services User for keyless access).
# Cost class: low: cents per image at medium quality (image models bill per image token; check the pricing page).
# Clean-up: delete the image model deployment when you finish the chapter; delete labs/ch10/out/ locally.
"""Generate one catalogue image for Trailhead Gear Rentals from a text prompt (keyless)."""
import base64
import os
import sys
from pathlib import Path

from azure.identity import DefaultAzureCredential, get_bearer_token_provider
from openai import OpenAI

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src" / "python"))   # so `python labs/ch10/...` finds trailhead_ai
from trailhead_ai.ch10_image_request import check_generation_options

endpoint = os.environ["AZURE_OPENAI_ENDPOINT"].rstrip("/")   # https://<resource>.openai.azure.com
deployment = os.environ["IMAGE_DEPLOYMENT_NAME"]             # the name you gave the image model deployment

token_provider = get_bearer_token_provider(DefaultAzureCredential(), "https://ai.azure.com/.default")
client = OpenAI(base_url=f"{endpoint}/openai/v1/", api_key=token_provider)

options = {
    "prompt": (
        "Product photo for an outdoor gear rental catalogue: a green two-person tent pitched on a grassy ridge "
        "at sunrise, no people, no text, no logos, soft natural light, wide shot"
    ),
    "n": 1,
    "size": "1536x1024",
    "quality": "medium",
    "output_format": "png",
}
problems = check_generation_options(options)
if problems:
    raise SystemExit("Fix the request first: " + "; ".join(problems))

result = client.images.generate(model=deployment, **options)

out_dir = Path(__file__).parent / "out"
out_dir.mkdir(exist_ok=True)
for index, image in enumerate(result.data, start=1):
    path = out_dir / f"tent_{index}.png"
    path.write_bytes(base64.b64decode(image.b64_json))   # GPT-image models return base64, not a URL
    print("saved", path)
