"""Chapter 12 offline helpers: text analysis request and response shapes. No Azure calls are made here.

The shapes follow the public documentation read on 2026-12-14 (see labs/ch12/SOURCES.md):
- Azure Translator text translation, API version 2026-06-06: request `inputs[].targets[]`, response `value[].translations[]`.
- Azure AI Content Safety, Analyze text: response `categoriesAnalysis[]` with `category` and `severity`.
- Azure Language PII detection: each entity has `offset` and `length` into the input text.
"""
from __future__ import annotations

TONES = ("formal", "informal", "neutral")
NMT_DEPLOYMENT = "general"  # reserved Translator name for neural machine translation


def build_translate_request(texts, to, source=None, deployment=None, tone=None):
    """Build the JSON body of a 2026-06-06 translate call.

    `to` is a list of target language codes. Leave `deployment` empty for neural machine translation;
    pass the name of a language model deployment for LLM translation. This helper allows `tone` only
    together with a model deployment, because the documentation describes tone as a control of
    generative-model translation.
    """
    if not texts or not to:
        raise ValueError("at least one text and one target language are required")
    if tone is not None and tone not in TONES:
        raise ValueError(f"tone must be one of {TONES}")
    if tone is not None and deployment in (None, NMT_DEPLOYMENT):
        raise ValueError("tone needs a language model deployment")
    inputs = []
    for text in texts:
        targets = []
        for language in to:
            target = {"language": language}
            if deployment:
                target["deploymentName"] = deployment
            if tone:
                target["tone"] = tone
            targets.append(target)
        item = {"text": text, "targets": targets}
        if source:
            item["language"] = source  # omitted: the service detects the source language
        inputs.append(item)
    return {"inputs": inputs}


def parse_translate_response(response):
    """Return one `{language: text}` dictionary per input, in input order."""
    return [{t["language"]: t["text"] for t in item["translations"]} for item in response["value"]]


def moderation_decision(categories_analysis, block_at=4):
    """Turn an Analyze text result into the application's decision.

    The API returns severities and does not block anything by itself. The caller chooses the threshold.
    With the default four-level output the severities are 0, 2, 4 and 6.
    """
    reasons = sorted(c["category"] for c in categories_analysis if c["severity"] >= block_at)
    highest = max((c["severity"] for c in categories_analysis), default=0)
    return {"blocked": bool(reasons), "reasons": reasons, "highest_severity": highest}


def redact(text, entities, mask="*"):
    """Mask every detected entity, using the `offset` and `length` the PII result reports."""
    chars = list(text)
    for entity in entities:
        start = entity["offset"]
        end = start + entity["length"]
        if start < 0 or end > len(chars):
            raise ValueError("entity span is outside the text")
        chars[start:end] = mask * entity["length"]
    return "".join(chars)
