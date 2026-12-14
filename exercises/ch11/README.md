# Chapter 11 exercise: gate an uploaded photo before the model sees it

Trailhead's returns assistant accepts customer photos. A photo can show harmful content, and it can carry text that
tries to give the model instructions. Before a multimodal model reads a photo, the app makes two checks and your
function turns their answers into one decision.

## Inputs
- `moderation`: the body returned by Content Safety `image:analyze`, for example
  `{"categoriesAnalysis": [{"category": "Hate", "severity": 2}, {"category": "Violence", "severity": 0}, ...]}`.
  Image severities are 0, 2, 4 or 6.
- `shield`: the body returned by `text:shieldPrompt` for the text that OCR read from the photo, for example
  `{"userPromptAnalysis": {"attackDetected": false}, "documentsAnalysis": [{"attackDetected": true}]}`.

Shapes: <https://learn.microsoft.com/en-us/azure/ai-services/content-safety/quickstart-image> and
<https://learn.microsoft.com/en-us/azure/ai-services/content-safety/quickstart-jailbreak> (both read 2026-12-14).

## Task
Finish `gate_image` in `starter_image_gate.py`. Return `{"action": "allow" | "review" | "reject", "reasons": [...]}`.

| # | Rule | Reason text | Action |
|---|---|---|---|
| 1 | A result list is missing (`categoriesAnalysis` or `documentsAnalysis`) | `moderation result missing` / `shield result missing` | review; skip the other rules |
| 2 | A category has severity at or above `reject_at` (default 4) | `Violence severity 4` | reject |
| 3 | A document has `attackDetected` true | `embedded text 1 looks like a prompt attack` (1-based) | reject |
| 4 | Otherwise, a category has severity above 0 | `Hate severity 2` | review |
| 5 | No reasons | (empty list) | allow |

The thresholds and the three actions are Trailhead's policy for this exercise. The services only report: the
documentation says the application decides whether to allow, block or review.

## Run
From the repository root:
```
python -m pytest -q exercises/ch11
```
The 7 tests fail with `NotImplementedError` until you write the function. No image and no Azure resource is needed.

## Help
- `flagged_categories` and `attacked_documents` in `src/python/trailhead_ai/ch11_visual_checks.py` do the reading.
- Reference solution: `solutions/ch11/image_gate.py`; its recorded test run is in `solutions/ch11/VERIFIED.md`.
- `labs/ch11/screen_image.py` shows where the two responses come from (not yet run).
