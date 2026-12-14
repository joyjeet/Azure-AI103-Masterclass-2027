# Chapter 4: what was run, and what was not

Run on 2026-12-13 (macOS, Python 3.15.2, pytest 9.2.0), from the `course_repo` folder. Timings vary from run to run.

## Offline code (run)

Command:

```
python -m pytest -q -p no:cacheprovider solutions/ch04
```

Real output:

```
.........................                                                [100%]
25 passed in 0.06s
```

The 25 tests are 16 for the exercise solution (`test_ch04_retry_solution.py`) and 9 for the helper module
`src/python/trailhead_ai/ch04_rate_limits.py` (`test_ch04_rate_limits.py`).

The starter fails on purpose until the learner implements it:

```
python -m pytest -q -p no:cacheprovider exercises/ch04
```

Last line of the real output:

```
16 failed in 0.11s
```

Interpreter note: the tests were run with a Python 3.15.2 virtual environment that contains only pytest 9.2.0.
The interpreter named in the authoring brief had no pytest installed, so it was not used.

## Azure labs (not run)

Nothing under `labs/ch04/` was run. No Azure resource was created, no sign-in took place and no GitHub workflow
was started. These files were written from the documentation listed in `labs/ch04/SOURCES.md`:

- `labs/ch04/keyless_project_client.py`
- `labs/ch04/keyless_token_provider.py`
- `labs/ch04/rate_limit_headers.py`
- `labs/ch04/retry_options.py`
- `labs/ch04/agent-evaluation.workflow.yml` and `labs/ch04/eval-data.json`

They were only checked for valid Python syntax (`ast.parse`) and valid JSON. Run and capture them during production.
`retry_options.py` applies `with_options(max_retries=...)` to the client returned by `get_openai_client()`; the
documentation shows that call on the `AzureOpenAI` client, so confirm it in the first production run.
