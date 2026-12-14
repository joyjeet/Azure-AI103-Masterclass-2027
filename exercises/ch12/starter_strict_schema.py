"""Chapter 12 exercise starter: check a JSON Schema against the documented structured-output rules.

Complete `check_strict_schema`. Read exercises/ch12/README.md first. Standard library only.
"""
from __future__ import annotations

# Keywords the documentation lists as not supported, by JSON Schema type.
UNSUPPORTED = {
    "string": ("minLength", "maxLength", "pattern", "format"),
    "number": ("minimum", "maximum", "multipleOf"),
    "integer": ("minimum", "maximum", "multipleOf"),
    "object": ("patternProperties", "unevaluatedProperties", "propertyNames", "minProperties", "maxProperties"),
    "array": ("unevaluatedItems", "contains", "minContains", "maxContains", "minItems", "maxItems", "uniqueItems"),
}
MAX_PROPERTIES = 100
MAX_DEPTH = 5


def check_strict_schema(schema):
    """Return a list of problems, each as "<path>: <message>". An empty list means the schema passes.

    Paths: "$" is the root, "$.name" a property, "$.name[]" the items of an array, "$.name.anyOf[0]" a union member.
    Messages (exact text, the tests compare them):
      "the root cannot be anyOf"
      "the root must be an object"
      "additionalProperties must be false"
      "not in required: a, b"            (missing names sorted, comma and space between them)
      "keyword <keyword> is not supported for <type>"
      "nesting deeper than 5 levels"     (the root object is level 1)
      "<n> object properties, at most 100 allowed"   (reported once, on "$")
    """
    raise NotImplementedError("write check_strict_schema")
