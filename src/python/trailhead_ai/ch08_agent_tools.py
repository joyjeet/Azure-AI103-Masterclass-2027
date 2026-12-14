"""Chapter 8 offline helpers: function tool schemas for the Trailhead rental assistant, and their checks.

Runs without Azure (standard library only). Nothing here calls a model.

The shapes follow the Microsoft Foundry documentation:
- A function tool has a name, a description, a JSON Schema in `parameters` and an optional `strict` flag
  (https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/function-calling, page date 2026-12-05).
- With `strict: true` every property is listed in `required` and every object sets
  `additionalProperties: false`; an optional value is written as a union with "null"
  (https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/structured-outputs, page date 2026-08-24).
- The model returns a `function_call` item (`name`, `arguments` as a JSON string, `call_id`); the application
  runs the function and sends back a `function_call_output` item with the same `call_id`.

The prices and rules are those of the fictional company in data/catalog.json and data/docs/rental_policy.md.
"""
from __future__ import annotations

import json
import re
from decimal import ROUND_HALF_UP, Decimal
from typing import Any, Callable, Mapping

from trailhead_ai.paths import CATALOG

NAME_PATTERN = re.compile(r"^[A-Za-z0-9_-]{1,64}$")
JSON_TYPES: dict[str, tuple[type, ...]] = {
    "string": (str,),
    "integer": (int,),
    "number": (int, float),
    "boolean": (bool,),
    "null": (type(None),),
}

AGENT_INSTRUCTIONS = (
    "You are the rental assistant of Trailhead Gear Rentals. "
    "Goal: help a customer choose gear and understand the price and the rental rules. "
    "Use get_product for facts about one product. Use quote_rental for every price; never calculate a price yourself. "
    "Answer policy questions only from the retrieved policy documents and name the document. "
    "If a tool returns an error or no result, say what happened and ask one follow-up question. "
    "You cannot create, change or cancel a booking."
)

GET_PRODUCT_TOOL: dict[str, Any] = {
    "type": "function",
    "name": "get_product",
    "description": "Look up one Trailhead rental product by its SKU. Returns name, category, daily rate in euros and notes.",
    "parameters": {
        "type": "object",
        "properties": {
            "sku": {"type": "string", "description": "The product SKU, for example TG-TENT-2."},
        },
        "required": ["sku"],
        "additionalProperties": False,
    },
    "strict": True,
}

QUOTE_RENTAL_TOOL: dict[str, Any] = {
    "type": "function",
    "name": "quote_rental",
    "description": "Calculate the price of renting one product for a number of days, with discounts and deposit.",
    "parameters": {
        "type": "object",
        "properties": {
            "sku": {"type": "string", "description": "The product SKU, for example TG-KAYAK-1."},
            "days": {"type": "integer", "description": "Number of rental days, 1 or more.", "minimum": 1},
            "member": {"type": "boolean", "description": "True when the customer is a Trailhead member."},
        },
        "required": ["sku", "days", "member"],
        "additionalProperties": False,
    },
    "strict": True,
}

TOOL_SCHEMAS: list[dict[str, Any]] = [GET_PRODUCT_TOOL, QUOTE_RENTAL_TOOL]


def validate_tool_schema(tool: Mapping[str, Any]) -> list[str]:
    """Return a list of problems in a function tool definition. An empty list means it passed these checks."""
    problems: list[str] = []
    if tool.get("type") != "function":
        problems.append("type must be 'function'")
    name = tool.get("name")
    if not isinstance(name, str) or not NAME_PATTERN.match(name):
        problems.append("name must be 1-64 characters: letters, digits, underscore or hyphen")
    description = tool.get("description")
    if not isinstance(description, str) or len(description.strip()) < 10:
        problems.append("description is missing or too short for the model to choose the tool")
    parameters = tool.get("parameters")
    if not isinstance(parameters, Mapping) or parameters.get("type") != "object":
        problems.append("parameters must be a JSON Schema of type 'object'")
        return problems
    properties = parameters.get("properties", {})
    if not isinstance(properties, Mapping):
        problems.append("parameters.properties must be an object")
        return problems
    required = parameters.get("required", [])
    for key in required:
        if key not in properties:
            problems.append(f"required names '{key}', which is not in properties")
    for key, spec in properties.items():
        types = spec.get("type")
        for t in [types] if isinstance(types, str) else list(types or []):
            if t not in JSON_TYPES:
                problems.append(f"property '{key}' has an unsupported type '{t}'")
        if not types:
            problems.append(f"property '{key}' has no type")
        if not spec.get("description"):
            problems.append(f"property '{key}' has no description")
    if tool.get("strict") is True:
        if parameters.get("additionalProperties") is not False:
            problems.append("strict mode needs additionalProperties: false")
        for key in properties:
            if key not in required:
                problems.append(f"strict mode needs every property in required; '{key}' is missing")
    return problems


def validate_arguments(tool: Mapping[str, Any], arguments: Mapping[str, Any]) -> list[str]:
    """Check arguments produced by a model against the tool's parameter schema. Returns a list of problems."""
    parameters = tool["parameters"]
    properties: Mapping[str, Any] = parameters.get("properties", {})
    problems: list[str] = []
    for key in parameters.get("required", []):
        if key not in arguments:
            problems.append(f"missing required argument '{key}'")
    for key, value in arguments.items():
        if key not in properties:
            if parameters.get("additionalProperties") is False:
                problems.append(f"unexpected argument '{key}'")
            continue
        spec = properties[key]
        types = spec.get("type", [])
        allowed = [types] if isinstance(types, str) else list(types)
        ok = any(isinstance(value, JSON_TYPES[t]) for t in allowed if t in JSON_TYPES)
        if isinstance(value, bool) and "boolean" not in allowed:
            ok = False  # in Python, bool is a subclass of int; JSON keeps them apart
        if not ok:
            problems.append(f"argument '{key}' must be of type {' or '.join(allowed)}")
            continue
        if "enum" in spec and value not in spec["enum"]:
            problems.append(f"argument '{key}' must be one of {spec['enum']}")
        if "minimum" in spec and isinstance(value, (int, float)) and value < spec["minimum"]:
            problems.append(f"argument '{key}' must be at least {spec['minimum']}")
    return problems


def load_catalog() -> dict[str, dict[str, Any]]:
    """Return the fictional catalogue as a dictionary keyed by SKU."""
    return {item["sku"]: item for item in json.loads(CATALOG.read_text(encoding="utf-8"))}


def get_product(sku: str) -> dict[str, Any]:
    """Tool implementation: one catalogue entry, or an error object the model can explain to the user."""
    item = load_catalog().get(sku.strip().upper())
    if item is None:
        return {"error": f"unknown sku '{sku}'"}
    return item


def _money(value: Decimal) -> float:
    return float(value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def quote_rental(sku: str, days: int, member: bool) -> dict[str, Any]:
    """Tool implementation of data/docs/rental_policy.md.

    Weekly discount: 15 percent for 7 days or longer. Member discount: a further 10 percent, applied after the
    weekly discount. Deposit: 20 percent of the rental price, with a minimum of 10 euros.
    """
    item = load_catalog().get(sku.strip().upper())
    if item is None:
        return {"error": f"unknown sku '{sku}'"}
    if days < 1:
        return {"error": "days must be 1 or more"}
    subtotal = Decimal(item["daily_rate_eur"]) * days
    price = subtotal
    discounts: list[str] = []
    if days >= 7:
        price = price * Decimal("0.85")
        discounts.append("weekly 15%")
    if member:
        price = price * Decimal("0.90")
        discounts.append("member 10%")
    deposit = max(price * Decimal("0.20"), Decimal("10"))
    return {
        "sku": item["sku"],
        "days": days,
        "subtotal_eur": _money(subtotal),
        "discounts": discounts,
        "price_eur": _money(price),
        "deposit_eur": _money(deposit),
    }


ToolRegistry = dict[str, tuple[Mapping[str, Any], Callable[..., Any]]]

REGISTRY: ToolRegistry = {
    "get_product": (GET_PRODUCT_TOOL, get_product),
    "quote_rental": (QUOTE_RENTAL_TOOL, quote_rental),
}
