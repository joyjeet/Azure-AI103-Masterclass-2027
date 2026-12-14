"""DEBUGGING EXERCISE, chapter 14: the fixed file. Its code is the same as solutions/ch14/analyzer_check.py.

Compare it with exercises/ch14/debug/broken_ch14_extract_confidence.py. Check it from the repository root:
    python -m pytest -q solutions/ch14/debug
"""
from __future__ import annotations

import re

BASE_ANALYZERS = ("prebuilt-document", "prebuilt-audio", "prebuilt-video", "prebuilt-image")
FIELD_TYPES = ("string", "number", "boolean", "date", "object", "array")
METHODS = ("generate", "extract", "classify")
ANALYZER_ID = re.compile(r"^[A-Za-z0-9._]+$")
MAX_NESTING = 3


def check_analyzer(definition):
    """Return `{"errors": [...], "warnings": [...]}`; each entry is "<path>: <message>", sorted."""
    errors, warnings = [], []
    analyzer_id = definition.get("analyzerId", "")
    if not ANALYZER_ID.match(analyzer_id):
        errors.append("analyzerId: use letters, numbers, dots or underscores")
    if analyzer_id.startswith("prebuilt-"):
        errors.append("analyzerId: must not use a prebuilt analyzer name")
    if definition.get("baseAnalyzerId") not in BASE_ANALYZERS:
        errors.append("baseAnalyzerId: must be one of " + ", ".join(BASE_ANALYZERS))
    analyzer_level = bool(definition.get("config", {}).get("estimateFieldSourceAndConfidence", False))
    fields = definition.get("fieldSchema", {}).get("fields", {})
    for name, field in fields.items():
        _check_field(field, f"fields.{name}", 1, analyzer_level, errors, warnings)
    return {"errors": sorted(errors), "warnings": sorted(warnings)}


def _check_field(field, path, depth, analyzer_level, errors, warnings):
    kind = field.get("type")
    if kind not in FIELD_TYPES:
        errors.append(f"{path}: type must be one of " + ", ".join(FIELD_TYPES))
    method = field.get("method")
    if method is not None and method not in METHODS:
        errors.append(f"{path}: method must be one of " + ", ".join(METHODS))
    if method == "extract" and not field.get("estimateSourceAndConfidence", analyzer_level):
        errors.append(f"{path}: extract requires estimateSourceAndConfidence")
    if method == "classify" and not field.get("enum"):
        warnings.append(f"{path}: classify works best with an enum")
    if depth == 1 and not field.get("description"):
        warnings.append(f"{path}: no description")
    if depth > MAX_NESTING:
        warnings.append(f"{path}: nested deeper than {MAX_NESTING} levels")
    if kind == "array":
        if not isinstance(field.get("items"), dict):
            errors.append(f"{path}: array needs items")
        else:
            _check_field(field["items"], f"{path}[]", depth + 1, analyzer_level, errors, warnings)
    if kind == "object":
        if not isinstance(field.get("properties"), dict) or not field["properties"]:
            errors.append(f"{path}: object needs properties")
        else:
            for name, child in field["properties"].items():
                _check_field(child, f"{path}.{name}", depth + 1, analyzer_level, errors, warnings)


if __name__ == "__main__":
    import json
    import sys

    report = check_analyzer(json.loads(open(sys.argv[1], encoding="utf-8").read()))
    for level in ("errors", "warnings"):
        for line in report[level]:
            print(f"{level[:-1].upper()} {line}")
    print(f"{len(report['errors'])} error(s), {len(report['warnings'])} warning(s)")
    sys.exit(1 if report["errors"] else 0)
