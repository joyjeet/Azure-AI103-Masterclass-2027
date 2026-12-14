# Chapter 5: what was run, and what was not

Run on 2026-12-13 (macOS, Python 3.15.2, pytest 9.2.0), from the `course_repo` folder. Timings vary from run to run.

## Offline code (run)

Command:

```
python -m pytest -q -p no:cacheprovider solutions/ch05
```

Real output:

```
.................................                                        [100%]
33 passed in 0.06s
```

The 33 tests are 20 for the exercise solution (`test_ch05_approval_solution.py`) and 13 for the helper module
`src/python/trailhead_ai/ch05_safety.py` (`test_ch05_safety.py`).

The starter fails on purpose until the learner implements it:

```
python -m pytest -q -p no:cacheprovider exercises/ch05
```

Last line of the real output:

```
20 failed in 0.13s
```

Interpreter note: the tests were run with a Python 3.15.2 virtual environment that contains only pytest 9.2.0.
The interpreter named in the authoring brief had no pytest installed, so it was not used.

## Azure labs (not run)

Nothing under `labs/ch05/` was run. No Azure resource was created, no sign-in took place, no guardrail was
configured and no agent was created. These files were written from the documentation listed in
`labs/ch05/SOURCES.md` and were only checked for valid Python syntax (`ast.parse`):

- `labs/ch05/blocked_prompt_handling.py`
- `labs/ch05/content_safety_text.py`
- `labs/ch05/safety_evaluation.py`
- `labs/ch05/mcp_approval_agent.py`

Points to confirm in the first production run:
- `blocked_prompt_handling.py` relies on the response shapes documented for chat completions on the classic
  content filtering page (HTTP 400 with code `content_filter`; `finish_reason` `content_filter`).
- `content_safety_text.py` needs an environment variable `CONTENT_SAFETY_ENDPOINT` that is not yet in `.env.example`.
- `mcp_approval_agent.py` needs `MCP_SERVER_URL` and `MCP_CONNECTION_NAME` and uses `allow_preview=True` as the
  documented sample does.
- The response dictionaries in `test_ch05_safety.py` are course fixtures in the documented shape, not captured
  service responses.
