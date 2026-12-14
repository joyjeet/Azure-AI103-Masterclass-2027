"""DEBUGGING EXERCISE, chapter 11: the fixed file. Its code is the same as solutions/ch11/image_gate.py.

Compare it with exercises/ch11/debug/broken_ch11_fail_closed.py. Check it from the repository root:
    python -m pytest -q solutions/ch11/debug
"""
from trailhead_ai.ch11_visual_checks import attacked_documents, flagged_categories


def gate_image(moderation: dict, shield: dict, reject_at: int = 4) -> dict:
    """Combine an image moderation response and a Prompt Shields response into one decision."""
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
