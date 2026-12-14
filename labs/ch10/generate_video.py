# NOT YET RUN: written from the documentation on 2026-12-14; no Azure resource was used. Run and capture during production.
# Follows: https://learn.microsoft.com/en-us/azure/foundry/openai/concepts/video-generation
#          (sections "videos.create()", "Create a video and poll job status", "Download video" and
#           "Video generation from reference source"; page updated 2026-11-24; the model is in preview)
# Resources: a Microsoft Foundry (Azure OpenAI) resource with a deployed Sora 2 video model in a supported region.
# Cost class: medium: under 5 USD (video is billed per second of output; keep the clip short).
# Clean-up: delete the video deployment when you finish; delete labs/ch10/out/ locally. Jobs expire on the service.
"""Generate a short clip from text, or from text plus one reference image used as the first frame (keyless)."""
import os
import time
from pathlib import Path

from azure.identity import DefaultAzureCredential, get_bearer_token_provider
from openai import OpenAI

endpoint = os.environ["AZURE_OPENAI_ENDPOINT"].rstrip("/")
deployment = os.environ["VIDEO_DEPLOYMENT_NAME"]
reference_image = os.environ.get("REFERENCE_IMAGE")   # optional: a JPEG, PNG or WebP of exactly the output size

token_provider = get_bearer_token_provider(DefaultAzureCredential(), "https://ai.azure.com/.default")
client = OpenAI(base_url=f"{endpoint}/openai/v1/", api_key=token_provider)

request = {
    "model": deployment,
    "prompt": (
        "Wide shot of a green two-person tent on a grassy ridge at sunrise. The tent fabric moves in a light "
        "wind. Slow push-in camera. No people."
    ),
    "size": "1280x720",
}
if reference_image:
    with open(reference_image, "rb") as image_file:      # the reference image must match `size` exactly
        video = client.videos.create(input_reference=image_file, **request)
else:
    video = client.videos.create(**request)
print("job", video.id, "status", video.status)

while video.status not in ("completed", "failed", "cancelled"):   # video generation is asynchronous
    time.sleep(20)
    video = client.videos.retrieve(video.id)
    print("status", video.status)

if video.status != "completed":
    raise SystemExit(f"The job ended as {video.status}: {video.error}")

out_dir = Path(__file__).parent / "out"
out_dir.mkdir(exist_ok=True)
content = client.videos.download_content(video.id, variant="video")
content.write_to_file(str(out_dir / "tent_clip.mp4"))
print("saved", out_dir / "tent_clip.mp4", "- keep this id for remix_video.py:", video.id)
