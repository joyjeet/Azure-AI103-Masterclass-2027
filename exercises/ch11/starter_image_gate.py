"""Chapter 11 exercise (starter): decide what happens to an uploaded photo before a model sees it.

Finish `gate_image`. Run the tests beside this file until they pass:
    python -m pytest -q exercises/ch11
Standard library only. Use the helpers imported below; do not call Azure.
"""
from trailhead_ai.ch11_visual_checks import attacked_documents, flagged_categories  # noqa: F401


def gate_image(moderation: dict, shield: dict, reject_at: int = 4) -> dict:
    """Combine an image moderation response and a Prompt Shields response into one decision.

    `moderation` is the body returned by image:analyze, `shield` the body returned by text:shieldPrompt for the
    text that was read from the image. Return {"action": ..., "reasons": [...]}.

    Rules, in this order (see README.md):
    1. A response without its result list is never treated as clean:
       no "categoriesAnalysis" -> reason "moderation result missing"
       no "documentsAnalysis"  -> reason "shield result missing"
       If either is missing, the action is "review" and the other rules are skipped.
    2. Every category with severity >= reject_at  -> reason "Violence severity 4"            (action "reject")
    3. Every document with attackDetected true    -> reason "embedded text 1 looks like a prompt attack"
                                                     (1-based position, action "reject")
    4. Otherwise, every category with severity above 0 -> reason "Hate severity 2"           (action "review")
    5. No reasons at all                               -> action "allow"
    Reasons keep the order of the rules and, inside a rule, the order of the response.
    """
    raise NotImplementedError("write gate_image")
