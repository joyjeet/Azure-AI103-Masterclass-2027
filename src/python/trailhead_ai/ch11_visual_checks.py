"""Offline building blocks for multimodal understanding and visual safety (chapter 11).

Nothing here calls Azure. The request and response shapes are the documented ones (pages read on 2026-12-14):
- chat message with images: https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/gpt-with-vision
- Content Understanding result: https://learn.microsoft.com/en-us/azure/ai-services/content-understanding/quickstart/use-rest-api
- image moderation: https://learn.microsoft.com/en-us/azure/ai-services/content-safety/quickstart-image
- Prompt Shields: https://learn.microsoft.com/en-us/azure/ai-services/content-safety/quickstart-jailbreak
- object bounding boxes: https://learn.microsoft.com/en-us/azure/ai-services/computer-vision/concept-object-detection-40
The alt text rules follow Microsoft Support "Everything you need to know to write effective alt text" and the
W3C WAI images tutorial (tips and complex images).
"""
from __future__ import annotations

import re

MAX_IMAGES_PER_CALL = 10
DETAIL_LEVELS = ("auto", "low", "high")
REFERRING_PHRASES = ("image of", "picture of", "graphic of", "photo of", "icon of")


def image_message(text: str, image_urls: list[str], detail: str = "auto") -> dict:
    """Build the user message of a chat completion: one text part, then one image_url part per image."""
    if detail not in DETAIL_LEVELS:
        raise ValueError("detail must be auto, low or high")
    if not 1 <= len(image_urls) <= MAX_IMAGES_PER_CALL:
        raise ValueError("send 1 to 10 images per chat call")
    content = [{"type": "text", "text": text}]
    for url in image_urls:
        content.append({"type": "image_url", "image_url": {"url": url, "detail": detail}})
    return {"role": "user", "content": content}


def check_alt_text(alt_text: str, surrounding_text: str = "") -> list[str]:
    """Return the problems of an alt text (an empty list means it passes the three checks)."""
    text = " ".join(alt_text.split())
    if not text:
        return ["alt text is empty"]
    problems = []
    lowered = text.lower()
    opening = re.sub(r"^(an?|the)\s+", "", lowered)
    if opening.startswith(REFERRING_PHRASES):
        problems.append("do not start with a phrase that refers to the image itself")
    if len(re.findall(r"[.!?](?:\s|$)", text)) > 2:
        problems.append("longer than two sentences: keep the alt text short and move detail to a long description")
    if lowered.rstrip(".") in " ".join(surrounding_text.lower().split()):
        problems.append("repeats the surrounding text")
    return problems


def video_segments(analyze_result: dict) -> list[dict]:
    """List the segments of a Content Understanding video result: start, end and the Summary field."""
    segments = []
    for content in analyze_result.get("result", {}).get("contents", []):
        if content.get("kind") != "audioVisual":
            continue
        summary = content.get("fields", {}).get("Summary", {}).get("valueString", "")
        segments.append({"start_ms": content["startTimeMs"], "end_ms": content["endTimeMs"], "summary": summary})
    return segments


def box_corners(bounding_box: dict) -> tuple[int, int, int, int]:
    """Turn {"x", "y", "w", "h"} in pixels into (left, top, right, bottom)."""
    x, y = bounding_box["x"], bounding_box["y"]
    return x, y, x + bounding_box["w"], y + bounding_box["h"]


def flagged_categories(moderation: dict, at_or_above: int = 2) -> list[tuple[str, int]]:
    """Categories of an image moderation response whose severity is at or above a level, in response order."""
    return [(item["category"], item["severity"]) for item in moderation["categoriesAnalysis"]
            if item["severity"] >= at_or_above]


def shield_request(user_prompt: str, image_texts: list[str]) -> dict:
    """Body for text:shieldPrompt. Text read from images is third-party content, so it goes in documents."""
    return {"userPrompt": user_prompt, "documents": list(image_texts)}


def attacked_documents(shield: dict) -> list[int]:
    """1-based positions of the documents for which Prompt Shields reports attackDetected."""
    return [position for position, analysis in enumerate(shield["documentsAnalysis"], start=1)
            if analysis.get("attackDetected")]
