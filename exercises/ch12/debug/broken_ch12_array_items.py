"""DEBUGGING EXERCISE, chapter 12: a deliberately broken copy of solutions/ch12/strict_schema.py.

One line of `_walk` (or the lines around it) differs from the checked solution. Do not use this
file as a reference. Read exercises/ch12/DEBUGGING.md, reproduce the symptom, fix the bug in this file,
then run from the repository root:  python -m pytest -q exercises/ch12/debug
Offline only: standard library and the course helpers. No Azure call.
"""
from __future__ import annotations

UNSUPPORTED = {
    "string": ("minLength", "maxLength", "pattern", "format"),
    "number": ("minimum", "maximum", "multipleOf"),
    "integer": ("minimum", "maximum", "multipleOf"),
    "object": ("patternProperties", "unevaluatedProperties", "propertyNames", "minProperties", "maxProperties"),
    "array": ("unevaluatedItems", "contains", "minContains", "maxContains", "minItems", "maxItems", "uniqueItems"),
}
MAX_PROPERTIES = 100
MAX_DEPTH = 5


def _types(node):
    declared = node.get("type")
    if declared is None:
        return []
    return list(declared) if isinstance(declared, list) else [declared]


def check_strict_schema(schema):
    """Return a list of problems, each as "<path>: <message>". An empty list means the schema passes."""
    problems = []
    counter = {"properties": 0}
    if "anyOf" in schema:
        problems.append("$: the root cannot be anyOf")
    if "object" not in _types(schema):
        problems.append("$: the root must be an object")
    _walk(schema, "$", 1, problems, counter)
    if counter["properties"] > MAX_PROPERTIES:
        problems.append(f"$: {counter['properties']} object properties, at most {MAX_PROPERTIES} allowed")
    return problems


def _walk(node, path, depth, problems, counter):
    types = _types(node)
    for kind in types:
        for keyword in UNSUPPORTED.get(kind, ()):
            if keyword in node:
                problems.append(f"{path}: keyword {keyword} is not supported for {kind}")
    if "object" in types:
        if depth > MAX_DEPTH:
            problems.append(f"{path}: nesting deeper than {MAX_DEPTH} levels")
        properties = node.get("properties", {})
        counter["properties"] += len(properties)
        if node.get("additionalProperties") is not False:
            problems.append(f"{path}: additionalProperties must be false")
        missing = sorted(set(properties) - set(node.get("required", [])))
        if missing:
            problems.append(f"{path}: not in required: {', '.join(missing)}")
        for name, child in properties.items():
            _walk(child, f"{path}.{name}", depth + 1, problems, counter)
    for index, option in enumerate(node.get("anyOf", [])):
        _walk(option, f"{path}.anyOf[{index}]", depth, problems, counter)


if __name__ == "__main__":
    import json
    import sys

    found = check_strict_schema(json.loads(open(sys.argv[1], encoding="utf-8").read()))
    print("\n".join(sorted(found)) if found else "no problems")
    print(f"{len(found)} problem(s)")
    sys.exit(1 if found else 0)
