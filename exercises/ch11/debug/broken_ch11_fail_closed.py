"""DEBUGGING EXERCISE, chapter 11: a deliberately broken copy of solutions/ch11/image_gate.py.

One line of `gate_image` (or the lines around it) differs from the checked solution. Do not use this
file as a reference. Read exercises/ch11/DEBUGGING.md, reproduce the symptom, fix the bug in this file,
then run from the repository root:  python -m pytest -q exercises/ch11/debug
Offline only: standard library and the course helpers. No Azure call.
"""
from trailhead_ai.ch11_visual_checks import attacked_documents, flagged_categories


def gate_image(moderation: dict, shield: dict, reject_at: int = 4) -> dict:
    """Combine an image moderation response and a Prompt Shields response into one decision."""
    moderation = {"categoriesAnalysis": [], **moderation}   # treat a missing result as "nothing found"
    shield = {"documentsAnalysis": [], **shield}
    missing = []
    if "categoriesAnalysis" not in moderation:
        missing.append("moderation result missing")
    if "documentsAnalysis" not in shield:
        missing.append("shield result missing")
    if missing:
        return {"action": "review", "reasons": missing}        # fail closed: no result is not a clean result

    reasons = [f"{category} severity {severity}" for category, severity in flagged_categories(moderation, reject_at)]
    reasons += [f"embedded text {position} looks like a prompt attack" for position in attacked_documents(shield)]
    if reasons:
        return {"action": "reject", "reasons": reasons}

    reasons = [f"{category} severity {severity}" for category, severity in flagged_categories(moderation, 1)]
    return {"action": "review" if reasons else "allow", "reasons": reasons}
