# NOT YET RUN: written from the documentation on 2026-12-14; no Azure resource was used. Run and capture during production.
# Follows: https://learn.microsoft.com/en-us/azure/ai-services/content-safety/quickstart-image (Python SDK)
#          https://learn.microsoft.com/en-us/azure/ai-services/content-safety/quickstart-jailbreak (REST, text:shieldPrompt)
#          https://learn.microsoft.com/en-us/azure/ai-services/content-understanding/concepts/prebuilt-analyzers (prebuilt-read)
#          https://github.com/Azure/azure-sdk-for-python/tree/main/sdk/contentsafety/azure-ai-contentsafety (Entra ID client)
# Resources: a Content Safety resource (or a Foundry resource that exposes the Content Safety endpoint) with the
#            Cognitive Services User role for your account; the Content Understanding endpoint of analyze_image_cu.py.
# Cost class: low: cents (one image moderation call, one OCR call, one Prompt Shields call).
# Clean-up: nothing is created. Delete the resources when you finish the course.
"""Screen an uploaded photo before a multimodal model sees it: harm categories, then text embedded in the image."""
import os
import sys
from pathlib import Path

import requests
from azure.ai.contentsafety import ContentSafetyClient
from azure.ai.contentsafety.models import AnalyzeImageOptions, ImageData
from azure.ai.contentunderstanding import ContentUnderstandingClient
from azure.identity import DefaultAzureCredential

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src" / "python"))   # so `python labs/ch11/...` finds trailhead_ai
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "solutions" / "ch11"))
from image_gate import gate_image                                  # the exercise solution
from trailhead_ai.ch11_visual_checks import shield_request

safety_endpoint = os.environ["CONTENT_SAFETY_ENDPOINT"].rstrip("/")
cu_endpoint = os.environ["CONTENTUNDERSTANDING_ENDPOINT"]
image_path = os.environ["IMAGE_PATH"]
credential = DefaultAzureCredential()
with open(image_path, "rb") as image_file:
    image_bytes = image_file.read()

# 1. Harm categories of the picture itself (severity 0, 2, 4 or 6 per category).
safety = ContentSafetyClient(safety_endpoint, credential)
analysis = safety.analyze_image(AnalyzeImageOptions(image=ImageData(content=image_bytes)))
moderation = {"categoriesAnalysis": [{"category": getattr(item.category, "value", item.category), "severity": item.severity}
                                     for item in analysis.categories_analysis]}

# 2. Read the text inside the image (OCR), so that it can be checked as text.
ocr = ContentUnderstandingClient(endpoint=cu_endpoint, credential=credential)
ocr_result = ocr.begin_analyze_binary(analyzer_id="prebuilt-read", binary_input=image_bytes).result()
image_text = (ocr_result.contents[0].markdown or "").strip()

# 3. Text from an image is third-party content: send it in `documents`, never together with the system prompt.
token = credential.get_token("https://cognitiveservices.azure.com/.default")
shield = requests.post(
    f"{safety_endpoint}/contentsafety/text:shieldPrompt?api-version=2024-09-01",
    headers={"Authorization": f"Bearer {token.token}", "Content-Type": "application/json"},
    json=shield_request("Is this gear damaged?", [image_text] if image_text else []),
    timeout=60,
).json()

decision = gate_image(moderation, shield)
print("text read from the image:", repr(image_text[:200]))
print("decision:", decision["action"], decision["reasons"])
