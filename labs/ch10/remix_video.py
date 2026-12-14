# NOT YET RUN: written from the documentation on 2026-12-14; no Azure resource was used. Run and capture during production.
# Follows: https://learn.microsoft.com/en-us/azure/foundry/openai/concepts/video-generation
#          (section "Remix video"; page updated 2026-11-24; the model is in preview)
# Resources: the video deployment of generate_video.py and the id of a video that completed there.
# Cost class: medium: under 5 USD (a remix is a new render and is billed like one).
# Clean-up: delete the video deployment when you finish; delete labs/ch10/out/ locally.
"""Edit a generated video: remix a completed job with one narrow change (keyless)."""
import os
import sys
import time
from pathlib import Path

from azure.identity import DefaultAzureCredential, get_bearer_token_provider
from openai import OpenAI

if len(sys.argv) != 2:
    raise SystemExit("usage: python labs/ch10/remix_video.py <video_id of a completed job>")
source_video_id = sys.argv[1]

endpoint = os.environ["AZURE_OPENAI_ENDPOINT"].rstrip("/")
token_provider = get_bearer_token_provider(DefaultAzureCredential(), "https://ai.azure.com/.default")
client = OpenAI(base_url=f"{endpoint}/openai/v1/", api_key=token_provider)

video = client.videos.remix(
    video_id=source_video_id,
    prompt="Change the time of day to dusk with a warm orange sky.",   # one clear adjustment keeps the rest stable
)
print("remix job", video.id, "status", video.status)

while video.status not in ("completed", "failed", "cancelled"):
    time.sleep(20)
    video = client.videos.retrieve(video.id)
    print("status", video.status)

if video.status != "completed":
    raise SystemExit(f"The remix ended as {video.status}: {video.error}")

out_dir = Path(__file__).parent / "out"
out_dir.mkdir(exist_ok=True)
client.videos.download_content(video.id, variant="video").write_to_file(str(out_dir / "tent_clip_dusk.mp4"))
print("saved", out_dir / "tent_clip_dusk.mp4")
