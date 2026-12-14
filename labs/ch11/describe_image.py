# NOT YET RUN: written from the documentation on 2026-12-14; no Azure resource was used. Run and capture during production.
# Follows: https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/gpt-with-vision
#          (sections "API details", "Use a local image" and "Configure image detail level"; page updated 2026-11-24)
#          Prompt wording follows https://learn.microsoft.com/en-us/azure/foundry/openai/concepts/gpt-4-v-prompt-engineering
# Resources: a Microsoft Foundry (Azure OpenAI) resource with a deployed vision-enabled chat model; one photo of your own
#            (for example outdoor gear on a table). Do not use photos of people.
# Cost class: low: cents (four short chat calls with one image each).
# Clean-up: none for the calls; delete the model deployment when you finish the course.
"""Caption, alt text and visual question answering for one local photo with a multimodal chat model (keyless)."""
import base64
import os
import sys
from mimetypes import guess_type
from pathlib import Path

from azure.identity import DefaultAzureCredential, get_bearer_token_provider
from openai import OpenAI

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src" / "python"))   # so `python labs/ch11/...` finds trailhead_ai
from trailhead_ai.ch11_visual_checks import check_alt_text, image_message

endpoint = os.environ["AZURE_OPENAI_ENDPOINT"].rstrip("/")
deployment = os.environ["MODEL_DEPLOYMENT_NAME"]
image_path = os.environ["IMAGE_PATH"]                      # a local JPEG or PNG, at most 20 MB


def local_image_to_data_url(path: str) -> str:
    mime_type, _ = guess_type(path)
    with open(path, "rb") as image_file:
        encoded = base64.b64encode(image_file.read()).decode("utf-8")
    return f"data:{mime_type or 'application/octet-stream'};base64,{encoded}"


token_provider = get_bearer_token_provider(DefaultAzureCredential(), "https://ai.azure.com/.default")
client = OpenAI(base_url=f"{endpoint}/openai/v1/", api_key=token_provider)
data_url = local_image_to_data_url(image_path)

SYSTEM = (
    "You describe photos for Trailhead Gear Rentals, an outdoor gear rental company. "
    "Use only what is visible in the image. If something cannot be seen, say that it is not visible."
)
TASKS = {
    "concise caption": ("Write one sentence that says what this photo shows.", "low"),
    "detailed caption": ("Describe this photo in four to six sentences: items, colours, condition and setting.", "high"),
    "alt text": (
        "Write alt text for this photo on a product page: at most two sentences, the most important information "
        "first, and no phrase such as 'image of' or 'picture of'.",
        "low",
    ),
    "visual question": (
        "Is any damage visible on the gear in this photo? Name the part and where in the photo it is. "
        "If no damage is visible, answer exactly: No damage is visible.",
        "high",
    ),
}

for name, (prompt, detail) in TASKS.items():
    response = client.chat.completions.create(
        model=deployment,
        messages=[{"role": "system", "content": SYSTEM}, image_message(prompt, [data_url], detail=detail)],
        max_tokens=400,                                    # without a limit the output can be cut off
    )
    choice = response.choices[0]
    print(f"--- {name} (detail={detail}, finish_reason={choice.finish_reason})")
    print(choice.message.content)
    if name == "alt text":
        print("alt text check:", check_alt_text(choice.message.content or "") or "passes the three local checks")
