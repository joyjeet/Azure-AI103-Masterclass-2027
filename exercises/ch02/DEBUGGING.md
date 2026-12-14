# Chapter 2: debugging scenario

A deliberately broken copy of real course code, a symptom you can reproduce offline, and checks that pass once you fix it. Every output below is the real output of the command above it. Run on 2026-12-14, macOS (Darwin x86_64), Python 3.15.2, pytest 9.2.0, from the repository root. No Azure call is made.

## An endpoint copied with a trailing slash is rejected

**Files.** Broken: `exercises/ch02/debug/broken_ch02_endpoint.py` (a copy of `solutions/ch02/ch02_config_solution.py` with one change in `parse_project_endpoint`). Reproduce: `exercises/ch02/debug/reproduce_ch02.py`. Checks: `exercises/ch02/debug/test_ch02_debug_endpoint.py`.

**Symptom.** The project endpoint copied from the portal ends with `/`. The settings loader refuses it with a message that says one project name is required, although the endpoint has exactly one.

**Reproduce** (from the repository root; on Windows use `python` the same way, not run on Windows):

```bash
python exercises/ch02/debug/reproduce_ch02.py
```

Output:

```text
OK    ProjectEndpoint(resource='trailhead-foundry', project='rental-assistant')
ERROR the path must be /api/projects/<project-name>: one project name is required
```

**Run the checks:**

```bash
python -m pytest -q exercises/ch02/debug
```

Output (the failure lines and the summary; the full report also shows each traceback):

```text
test_endpoint_copied_with_a_trailing_slash: ValueError: the path must be /api/projects/<project-name>: one project name is required
FAILED exercises/ch02/debug/test_ch02_debug_endpoint.py::test_endpoint_copied_with_a_trailing_slash
1 failed, 2 passed in 0.05s
```

The debug folders are skipped by a plain `python -m pytest -q exercises/chNN` or `solutions/chNN` run (see the root `conftest.py`), so those recorded counts are unchanged. Name the `debug` folder to run these checks.

**Hint.** Print `parts.path` and the value of `project` for the URL with the slash. Which character makes the `"/" in project` check fail?

<details><summary>Fix</summary>

Remove one trailing `/` from the path before reading the project name (`parts.path.removesuffix("/")`). A path with two project names is still rejected, because the `"/" in project` check stays.

The change, from the broken file to `solutions/ch02/debug/fixed_ch02_endpoint.py`:

```diff
--- exercises/ch02/debug/broken_ch02_endpoint.py
+++ solutions/ch02/debug/fixed_ch02_endpoint.py
@@ (lines around the change) @@
     if not host.endswith(PROJECT_HOST_SUFFIX) or not resource or "." in resource:
         raise ValueError(f"expected {PROJECT_ENDPOINT_FORMAT}")
-    path = parts.path
+    path = parts.path.removesuffix("/")
     project = path.removeprefix(PROJECT_PATH_PREFIX)
     if not path.startswith(PROJECT_PATH_PREFIX) or not project or "/" in project:
```

After the fix:

```bash
python solutions/ch02/debug/reproduce_ch02_fixed.py
```

```text
OK    ProjectEndpoint(resource='trailhead-foundry', project='rental-assistant')
OK    ProjectEndpoint(resource='trailhead-foundry', project='rental-assistant')
```

```bash
python -m pytest -q solutions/ch02/debug
```

```text
3 passed in 0.02s
```

</details>
