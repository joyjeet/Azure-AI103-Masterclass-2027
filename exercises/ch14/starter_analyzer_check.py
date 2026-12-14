"""Chapter 14 exercise starter: check a Content Understanding analyzer definition before you create it.

Complete `check_analyzer`. Read exercises/ch14/README.md first. Standard library only.
"""
from __future__ import annotations

import re

BASE_ANALYZERS = ("prebuilt-document", "prebuilt-audio", "prebuilt-video", "prebuilt-image")
FIELD_TYPES = ("string", "number", "boolean", "date", "object", "array")
METHODS = ("generate", "extract", "classify")
ANALYZER_ID = re.compile(r"^[A-Za-z0-9._]+$")
MAX_NESTING = 3


def check_analyzer(definition):
    """Return `{"errors": [...], "warnings": [...]}`; each entry is "<path>: <message>", both lists sorted.

    Paths: "analyzerId", "baseAnalyzerId", "fields.<name>", "fields.<name>[]" for array items,
    "fields.<name>.<child>" for object properties. Top-level fields are nesting level 1.

    Errors (exact text):
      "analyzerId: use letters, numbers, dots or underscores"
      "analyzerId: must not use a prebuilt analyzer name"            (an id that starts with "prebuilt-")
      "baseAnalyzerId: must be one of prebuilt-document, prebuilt-audio, prebuilt-video, prebuilt-image"
      "<path>: type must be one of string, number, boolean, date, object, array"
      "<path>: method must be one of generate, extract, classify"     (a missing method is allowed)
      "<path>: extract requires estimateSourceAndConfidence"          (field value, else config.estimateFieldSourceAndConfidence)
      "<path>: array needs items"
      "<path>: object needs properties"
    Warnings (exact text):
      "<path>: classify works best with an enum"
      "<path>: no description"                                        (top-level fields only)
      "<path>: nested deeper than 3 levels"
    """
    raise NotImplementedError("write check_analyzer")
