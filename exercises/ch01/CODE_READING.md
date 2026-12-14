# Chapter 1: code-reading exercises

Read the code, answer the question on paper, then open the answer. Every snippet is copied exactly from the file and line range named above it. Every answer was checked by running the command shown under it; the output is the real output of that run. Run on 2026-12-14, macOS (Darwin x86_64), Python 3.15.2, pytest 9.2.0, from the repository root. No Azure call is made.

Commands use the macOS/Linux shell form. On Windows PowerShell set the path first, for example `$env:PYTHONPATH = "src/python;solutions/ch04"`, then run `python` and paste the lines (not run on Windows).

## 1. Which needs does the table understand?

`src/python/trailhead_ai/ch01_service_chooser.py`, lines 98-111:

```python
def known_signals(table: tuple[Option, ...] = TABLE) -> frozenset[str]:
    """Every need the table understands."""
    return frozenset(s for option in table for s in option.signals)


def validate_needs(needs: set[str] | frozenset[str], table: tuple[Option, ...] = TABLE) -> frozenset[str]:
    """Return the needs as a frozenset, or raise ValueError for an empty or unknown set."""
    wanted = frozenset(needs)
    if not wanted:
        raise ValueError("needs is empty: name at least one need")
    unknown = sorted(wanted - known_signals(table))
    if unknown:
        raise ValueError("unknown needs: " + ", ".join(unknown))
    return wanted
```

**Question.** What happens when you call `validate_needs({"citations", "speed", "agent", "cost"})`? Give the exception type and the exact message.

<details><summary>Answer</summary>

**Answer.** It raises `ValueError: unknown needs: cost, speed`.

**Why.** `validate_needs` subtracts every signal the table knows (`known_signals`) from the requested needs. `citations` and `agent` are known; `speed` and `cost` are not. Line 108 sorts the unknown names, so the message lists `cost` before `speed` whatever order the set had. Nothing is ranked: the check runs before any scoring.

**Check it** (from the repository root):

```bash
PYTHONPATH=src/python python - <<'EOF'
from trailhead_ai.ch01_service_chooser import validate_needs
try:
    validate_needs({"citations", "speed", "agent", "cost"})
except ValueError as error:
    print(f"ValueError: {error}")
EOF
```

Output:

```text
ValueError: unknown needs: cost, speed
```

</details>

## 2. Equal scores

`solutions/ch01/ch01_chooser_solution.py`, lines 7-15:

```python
def choose(needs: set[str], table: tuple[Option, ...] = TABLE, top: int = 3) -> list[Option]:
    """Return at most `top` options that match at least one need, best match first."""
    wanted = validate_needs(needs, table)
    if top < 1:
        raise ValueError("top must be 1 or more")
    scored = [(len(option.signals & wanted), position, option) for position, option in enumerate(table)]
    matches = [item for item in scored if item[0] > 0]
    matches.sort(key=lambda item: (-item[0], item[1]))  # score first, then table order
    return [option for _, _, option in matches[:top]]
```

**Question.** `choose({"agent"})` matches two rows with the same score. Which ids come back, in which order, and which line decides the order?

<details><summary>Answer</summary>

**Answer.** `['prompt_agent', 'hosted_agent']`. Line 14 decides.

**Why.** Both rows contain the signal `agent`, so both score 1. Line 12 stores the position of each row in the table next to its score, and line 14 sorts by `(-score, position)`. With equal scores the smaller position wins, and the prompt agent row comes before the hosted agent row in `TABLE`. That is the chapter's rule: when nothing points to custom code, the simpler prompt agent is listed first.

**Check it** (from the repository root):

```bash
PYTHONPATH=src/python:solutions/ch01 python - <<'EOF'
from ch01_chooser_solution import choose
print([option.id for option in choose({"agent"})])
EOF
```

Output:

```text
['prompt_agent', 'hosted_agent']
```

</details>

## 3. The top parameter

`solutions/ch01/ch01_chooser_solution.py`, lines 7-15:

```python
def choose(needs: set[str], table: tuple[Option, ...] = TABLE, top: int = 3) -> list[Option]:
    """Return at most `top` options that match at least one need, best match first."""
    wanted = validate_needs(needs, table)
    if top < 1:
        raise ValueError("top must be 1 or more")
    scored = [(len(option.signals & wanted), position, option) for position, option in enumerate(table)]
    matches = [item for item in scored if item[0] > 0]
    matches.sort(key=lambda item: (-item[0], item[1]))  # score first, then table order
    return [option for _, _, option in matches[:top]]
```

**Question.** What does `choose({"speech_to_text", "text_to_speech", "translate_text"}, top=1)` return, and what was cut off?

<details><summary>Answer</summary>

**Answer.** `['speech']`. The translator row was cut off by `top=1`.

**Why.** The speech row matches two needs (`speech_to_text`, `text_to_speech`) and scores 2; the translator row matches one and scores 1. Without `top` both are returned, best first. Line 15 slices the sorted list with `[:top]`, so `top=1` keeps only the speech row. Each prebuilt service has its own SDK and endpoint, which is why a design that needs both still uses two services.

**Check it** (from the repository root):

```bash
PYTHONPATH=src/python:solutions/ch01 python - <<'EOF'
from ch01_chooser_solution import choose
print([option.id for option in choose({"speech_to_text", "text_to_speech", "translate_text"})])
print([option.id for option in choose({"speech_to_text", "text_to_speech", "translate_text"}, top=1)])
EOF
```

Output:

```text
['speech', 'translator']
['speech']
```

</details>
