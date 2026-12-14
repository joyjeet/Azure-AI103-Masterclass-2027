"""Reproduce the chapter 3 debugging scenario with fixed_ch03_request.py. Run from the repository root:
    python solutions/ch03/debug/reproduce_ch03_fixed.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "src" / "python"))

import fixed_ch03_request as MOD  # noqa: E402

import json
from trailhead_ai.ch03_generation import PromptParts

parts = PromptParts(instructions="You answer questions about Trailhead Gear Rentals. Answer in one sentence.",
                    primary_content="Is fuel included with the stove?")
print(json.dumps(MOD.build_request("trailhead-chat", parts, temperature=0.0), indent=2))
