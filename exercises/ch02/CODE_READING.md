# Chapter 2: code-reading exercises

Read the code, answer the question on paper, then open the answer. Every snippet is copied exactly from the file and line range named above it. Every answer was checked by running the command shown under it; the output is the real output of that run. Run on 2026-12-14, macOS (Darwin x86_64), Python 3.15.2, pytest 9.2.0, from the repository root. No Azure call is made.

Commands use the macOS/Linux shell form. On Windows PowerShell set the path first, for example `$env:PYTHONPATH = "src/python;solutions/ch04"`, then run `python` and paste the lines (not run on Windows).

## 1. The wrong endpoint

`solutions/ch02/ch02_config_solution.py`, lines 21-41:

```python
def parse_project_endpoint(url: str) -> ProjectEndpoint:
    """Split a project endpoint into its resource name and project name."""
    value = url.strip()
    if "<" in value or ">" in value:
        raise ValueError("the endpoint still contains a placeholder: replace <...> with your names")
    parts = urlsplit(value)
    host = (parts.hostname or "").lower()
    if parts.scheme != "https":
        raise ValueError("a project endpoint starts with https://")
    if host.endswith(".openai.azure.com"):
        raise ValueError("this is the OpenAI v1 endpoint of the resource, not a project endpoint")
    if host.endswith(".cognitiveservices.azure.com"):
        raise ValueError("this is a Foundry Tools endpoint, not a project endpoint")
    resource = host.removesuffix(PROJECT_HOST_SUFFIX)
    if not host.endswith(PROJECT_HOST_SUFFIX) or not resource or "." in resource:
        raise ValueError(f"expected {PROJECT_ENDPOINT_FORMAT}")
    path = parts.path.removesuffix("/")
    project = path.removeprefix(PROJECT_PATH_PREFIX)
    if not path.startswith(PROJECT_PATH_PREFIX) or not project or "/" in project:
        raise ValueError(f"the path must be {PROJECT_PATH_PREFIX}<project-name>: one project name is required")
    return ProjectEndpoint(resource=resource, project=project)
```

**Question.** A learner pastes `https://trailhead-foundry.openai.azure.com/openai/v1/` into `FOUNDRY_PROJECT_ENDPOINT`. What does `parse_project_endpoint` do with it, and which line decides?

<details><summary>Answer</summary>

**Answer.** It raises `ValueError: this is the OpenAI v1 endpoint of the resource, not a project endpoint`. Lines 30-31 decide.

**Why.** The scheme is `https`, so line 28 passes. Line 30 checks the host before the generic format check on line 35, so the learner gets a message that names the actual mistake (the resource's OpenAI v1 endpoint) instead of a generic "expected format" message. The project endpoint has the form `https://<resource-name>.services.ai.azure.com/api/projects/<project-name>`.

**Check it** (from the repository root):

```bash
PYTHONPATH=src/python:solutions/ch02 python - <<'EOF'
from ch02_config_solution import parse_project_endpoint
try:
    parse_project_endpoint("https://trailhead-foundry.openai.azure.com/openai/v1/")
except ValueError as error:
    print(f"ValueError: {error}")
EOF
```

Output:

```text
ValueError: this is the OpenAI v1 endpoint of the resource, not a project endpoint
```

</details>

## 2. A combination the table does not have

`solutions/ch02/ch02_config_solution.py`, lines 56-67:

```python
def recommend_deployment_type(residency: str, workload: str) -> DeploymentType:
    """Return the documented deployment type for a data-residency need and a workload pattern."""
    if residency not in RESIDENCY:
        raise ValueError(f"residency must be one of {', '.join(RESIDENCY)}")
    if workload not in WORKLOAD:
        raise ValueError(f"workload must be one of {', '.join(WORKLOAD)}")
    processing = "global" if residency == "none" else residency
    billing = WORKLOAD[workload]
    for row in DEPLOYMENT_TYPES:
        if row.processing == processing and row.billing == billing:
            return row
    raise LookupError(f"no documented deployment type for residency={residency} and workload={workload}")
```

**Question.** What do `recommend_deployment_type("none", "large_async_jobs")` and `recommend_deployment_type("geography", "large_async_jobs")` return? Read `DEPLOYMENT_TYPES` in `src/python/trailhead_ai/ch02_project_config.py` (lines 54-63) as well.

<details><summary>Answer</summary>

**Answer.** `Global Batch` for the first call; the second raises `LookupError: no documented deployment type for residency=geography and workload=large_async_jobs`.

**Why.** Residency `none` becomes processing `global` (line 62) and `large_async_jobs` maps to billing `batch`, so the loop finds Global Batch. For `geography` the loop looks for a row with processing `geography` and billing `batch`; `DEPLOYMENT_TYPES` has batch rows only for global and data zone, so the loop ends and line 67 raises. The function never invents a row that the table does not have.

**Check it** (from the repository root):

```bash
PYTHONPATH=src/python:solutions/ch02 python - <<'EOF'
from ch02_config_solution import recommend_deployment_type
print(recommend_deployment_type("none", "large_async_jobs").name)
try:
    recommend_deployment_type("geography", "large_async_jobs")
except LookupError as error:
    print(f"LookupError: {error}")
EOF
```

Output:

```text
Global Batch
LookupError: no documented deployment type for residency=geography and workload=large_async_jobs
```

</details>

## 3. Blank settings

`solutions/ch02/ch02_config_solution.py`, lines 44-53:

```python
def load_settings(env: Mapping[str, str]) -> Settings:
    """Read the required settings, name every missing one, and parse the endpoint."""
    values = {name: (env.get(name) or "").strip() for name in REQUIRED_SETTINGS}
    missing = [name for name in REQUIRED_SETTINGS if not values[name]]
    if missing:
        raise ValueError("missing settings: " + ", ".join(missing))
    return Settings(
        endpoint=parse_project_endpoint(values["FOUNDRY_PROJECT_ENDPOINT"]),
        model_deployment=values["MODEL_DEPLOYMENT_NAME"],
    )
```

**Question.** What does `load_settings({"MODEL_DEPLOYMENT_NAME": "   "})` raise? Is a value made of spaces accepted?

<details><summary>Answer</summary>

**Answer.** It raises `ValueError: missing settings: FOUNDRY_PROJECT_ENDPOINT, MODEL_DEPLOYMENT_NAME`. A value made of spaces is not accepted.

**Why.** Line 46 strips every value, so `"   "` becomes the empty string and counts as missing, exactly like the absent endpoint. Line 47 keeps the order of `REQUIRED_SETTINGS`, and the message names every missing setting at once, so the learner fixes the `.env` file in one go.

**Check it** (from the repository root):

```bash
PYTHONPATH=src/python:solutions/ch02 python - <<'EOF'
from ch02_config_solution import load_settings
try:
    load_settings({"MODEL_DEPLOYMENT_NAME": "   "})
except ValueError as error:
    print(f"ValueError: {error}")
EOF
```

Output:

```text
ValueError: missing settings: FOUNDRY_PROJECT_ENDPOINT, MODEL_DEPLOYMENT_NAME
```

</details>
