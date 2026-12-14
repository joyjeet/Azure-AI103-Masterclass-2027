# Chapter 8: code-reading exercises

Read the code, answer the question on paper, then open the answer. Every snippet is copied exactly from the file and line range named above it. Every answer was checked by running the command shown under it; the output is the real output of that run. Run on 2026-12-14, macOS (Darwin x86_64), Python 3.15.2, pytest 9.2.0, from the repository root. No Azure call is made.

Commands use the macOS/Linux shell form. On Windows PowerShell set the path first, for example `$env:PYTHONPATH = "src/python;solutions/ch04"`, then run `python` and paste the lines (not run on Windows).

## 1. Arguments from a model

`src/python/trailhead_ai/ch08_agent_tools.py`, lines 119-145:

```python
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
```

**Question.** The model sends `{"sku": "TG-KAYAK-1", "days": true, "member": true, "coupon": "X"}` to `quote_rental`. Which problems does `validate_arguments(QUOTE_RENTAL_TOOL, ...)` report, in which order? Why is `true` not accepted for `days`?

<details><summary>Answer</summary>

**Answer.** `["argument 'days' must be of type integer", "unexpected argument 'coupon'"]`.

**Why.** All required arguments are present, so lines 124-126 add nothing. The loop then walks the arguments in the order the model sent them. In Python `True` is an instance of `int`, so line 135 alone would accept it; line 136 rejects a bool when the schema does not allow `boolean`, because JSON keeps the two types apart. `coupon` is not in `properties` and the schema sets `additionalProperties: false`.

**Check it** (from the repository root):

```bash
PYTHONPATH=src/python python - <<'EOF'
from trailhead_ai.ch08_agent_tools import QUOTE_RENTAL_TOOL, validate_arguments
print(validate_arguments(QUOTE_RENTAL_TOOL, {"sku": "TG-KAYAK-1", "days": True, "member": True, "coupon": "X"}))
EOF
```

Output:

```text
["argument 'days' must be of type integer", "unexpected argument 'coupon'"]
```

</details>

## 2. Two discounts and a deposit

`src/python/trailhead_ai/ch08_agent_tools.py`, lines 165-193:

```python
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
```

**Question.** `TG-KAYAK-1` costs 42 euros a day in `data/catalog.json`. What does `quote_rental("tg-kayak-1", 7, True)` return? In which order are the discounts applied?

<details><summary>Answer</summary>

**Answer.** `{'sku': 'TG-KAYAK-1', 'days': 7, 'subtotal_eur': 294.0, 'discounts': ['weekly 15%', 'member 10%'], 'price_eur': 224.91, 'deposit_eur': 44.98}`.

**Why.** The SKU is normalised to upper case (line 171). 42 x 7 = 294. The weekly discount is applied first (294 x 0.85 = 249.90), then the member discount (x 0.90 = 224.91). The deposit is 20 percent of the discounted price, 44.982, rounded half-up to 44.98 by `_money`; the 10-euro minimum does not apply. `Decimal` keeps the arithmetic exact until the final rounding.

**Check it** (from the repository root):

```bash
PYTHONPATH=src/python python - <<'EOF'
from trailhead_ai.ch08_agent_tools import quote_rental
print(quote_rental("tg-kayak-1", 7, True))
EOF
```

Output:

```text
{'sku': 'TG-KAYAK-1', 'days': 7, 'subtotal_eur': 294.0, 'discounts': ['weekly 15%', 'member 10%'], 'price_eur': 224.91, 'deposit_eur': 44.98}
```

</details>

## 3. Strict mode and an optional property

`src/python/trailhead_ai/ch08_agent_tools.py`, lines 110-116:

```python
    if tool.get("strict") is True:
        if parameters.get("additionalProperties") is not False:
            problems.append("strict mode needs additionalProperties: false")
        for key in properties:
            if key not in required:
                problems.append(f"strict mode needs every property in required; '{key}' is missing")
    return problems
```

**Question.** Copy `QUOTE_RENTAL_TOOL`, keep `strict: true`, and set `required` to `["sku", "days"]`. What does `validate_tool_schema` report?

<details><summary>Answer</summary>

**Answer.** `["strict mode needs every property in required; 'member' is missing"]`.

**Why.** With `strict: true`, line 113 requires every property to be listed in `required`. In strict mode an optional value is written as a union with `"null"` and is still listed as required; leaving it out of `required` is reported.

**Check it** (from the repository root):

```bash
PYTHONPATH=src/python python - <<'EOF'
import copy
from trailhead_ai.ch08_agent_tools import QUOTE_RENTAL_TOOL, validate_tool_schema
tool = copy.deepcopy(QUOTE_RENTAL_TOOL)
tool["parameters"]["required"] = ["sku", "days"]
print(validate_tool_schema(tool))
EOF
```

Output:

```text
["strict mode needs every property in required; 'member' is missing"]
```

</details>
