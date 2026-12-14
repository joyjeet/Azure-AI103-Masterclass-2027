# Chapter 3: what was verified

Run on 2026-12-14 (UTC), macOS (Darwin x86_64), Python 3.15.2, pytest 9.2.0. Standard library and pytest only.

## The solution and the helper module (from the repository root)
Command:
```
python -m pytest -q -p no:cacheprovider solutions/ch03
```
Last lines of the real output:
```
.......................................                                  [100%]
39 passed in 0.07s
```
What the 39 checks assert: the helper holds the documented temperature range and the list of parameters that most
reasoning models reject; `build_input` lays out supporting content, examples, question and cue in the documented
order and rejects a blank question; `build_request` returns only the keys that were set, puts the instructions in
`instructions`, accepts temperatures at both bounds, and rejects out-of-range temperatures, `temperature` with
`top_p`, either one for a reasoning model, bad `max_output_tokens` values, a blank deployment name and blank
instructions; `summarize_response` reads both fixtures, joins several text parts, tolerates a missing usage object,
rejects other status values and does not modify its input.

## The command-line form of the solution (from the repository root)
```
PYTHONPATH=src/python python solutions/ch03/ch03_request_solution.py
{
  "model": "trailhead-chat",
  "instructions": "You answer questions about Trailhead Gear Rentals. Answer in one sentence.",
  "input": "Context:\n---\nFuel canisters are sold separately.\n---\n\nQuestion: Do you deliver?\nAnswer: Yes, within 25 km of a shop for a flat fee.\n\nQuestion: Is fuel included with the stove?\nAnswer:",
  "temperature": 0.2,
  "max_output_tokens": 200
}
```
Exit status 0. This prints the request only; nothing is sent. On Windows PowerShell set the variable first:
`$env:PYTHONPATH = "src/python"` (not run on Windows).

## The starter (from the repository root)
```
python -m pytest -q -p no:cacheprovider exercises/ch03
...
36 failed, 3 passed in 0.25s
```
This is intended: the three starter functions raise `NotImplementedError` until the learner completes them. The
three checks that pass test the helper module only.

## All three chapters together (from the repository root)
```
python -m pytest -q -p no:cacheprovider solutions/ch01 solutions/ch02 solutions/ch03
93 passed in 0.12s
```

## Not verified here
- `labs/ch03/first_response.py`, `labs/ch03/chat_and_stream.py` and `labs/ch03/describe_image.py` call Microsoft
  Foundry. They were written from the official quickstart and the Responses API article and were NOT run. Only their
  Python syntax was checked (`ast.parse`). They have no recorded output. Run and capture them during production.
- No model was called, so no statement in this chapter about what a model answers comes from a run. The two
  response fixtures use documented field names with values written by the course author.
- The attribute names used on the SDK response object (`status`, `incomplete_details.reason`, `usage.input_tokens`,
  `usage.output_tokens`) follow the documented JSON fields; they were not exercised against the service.
- Whether a given deployment accepts `temperature` depends on the model. The lab script says so in a comment.
