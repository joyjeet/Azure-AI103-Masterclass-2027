"""Chapter 14 offline helpers: work with Content Understanding document results. No Azure calls are made here.

The shapes follow the public documentation read on 2026-12-14 (see labs/ch14/SOURCES.md):
- an analyze result has `result.contents[]`, each with `markdown` and `fields`;
- a field has a `type`, a typed value (`valueString`, `valueNumber`, ...) and, for document analyzers that
  estimate it, a `confidence` and a `source`;
- the Markdown of a document marks pages with HTML comments: `<!-- PageNumber="1" -->` and `<!-- PageBreak -->`.
"""
from __future__ import annotations

import re

PAGE_BREAK = "<!-- PageBreak -->"
PAGE_NUMBER = re.compile(r'<!-- PageNumber="([^"]+)" -->')
COMMENT = re.compile(r"<!--.*?-->", re.S)
VALUE_KEYS = ("valueString", "valueNumber", "valueBoolean", "valueDate", "valueArray", "valueObject")
# Review thresholds by field criticality, from the best-practices page.
THRESHOLDS = {"critical": 0.90, "important": 0.80, "non_critical": 0.70}


def field_value(field):
    """Return the typed value of one field of the REST response, or None when the field has no value."""
    for key in VALUE_KEYS:
        if key in field:
            return field[key]
    return None


def fields_needing_review(fields, criticality, default="important"):
    """List the fields a person should check: no value, no confidence, or a confidence under the threshold.

    `criticality` maps a field name to "critical", "important" or "non_critical".
    Returns `(name, reason)` tuples sorted by name.
    """
    review = []
    for name, field in fields.items():
        threshold = THRESHOLDS[criticality.get(name, default)]
        if field_value(field) is None:
            review.append((name, "no value"))
        elif "confidence" not in field:
            review.append((name, "no confidence score"))
        elif field["confidence"] < threshold:
            review.append((name, f"confidence {field['confidence']:.2f} below {threshold:.2f}"))
    return sorted(review)


def split_pages(markdown):
    """Split document Markdown at page breaks. Returns `[{"page": n, "text": ...}]` with comments removed.

    The page number comes from the `PageNumber` comment when present, otherwise from the position.
    """
    pages = []
    for index, part in enumerate(markdown.split(PAGE_BREAK), start=1):
        match = PAGE_NUMBER.search(part)
        number = int(match.group(1)) if match and match.group(1).isdigit() else index
        text = COMMENT.sub("", part).strip()
        if text:
            pages.append({"page": number, "text": text})
    return pages


def chunk_markdown(markdown, source):
    """Cut document Markdown into one chunk per heading section, keeping the provenance of every chunk.

    Each chunk is `{"source", "page", "heading", "text"}`. A table (`<table>...</table>`) is never split,
    because a section is kept whole. Text before the first heading of a page gets the heading "".
    """
    chunks = []
    heading = ""
    for page in split_pages(markdown):
        lines = []

        def flush():
            text = "\n".join(lines).strip()
            if text:
                chunks.append({"source": source, "page": page["page"], "heading": heading, "text": text})
            lines.clear()

        for line in page["text"].splitlines():
            if re.match(r"#{1,6} ", line):
                flush()
                heading = line.lstrip("#").strip()
            lines.append(line)
        flush()
    return chunks


def citation(chunk):
    """Format the provenance of a chunk for an answer, for example "damage_form.pdf, page 2, Fees"."""
    parts = [chunk["source"], f"page {chunk['page']}"]
    if chunk["heading"]:
        parts.append(chunk["heading"])
    return ", ".join(parts)
