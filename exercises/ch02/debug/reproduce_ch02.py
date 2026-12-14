"""Reproduce the chapter 2 debugging scenario with broken_ch02_endpoint.py. Run from the repository root:
    python exercises/ch02/debug/reproduce_ch02.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "src" / "python"))

import broken_ch02_endpoint as MOD  # noqa: E402

for url in ("https://trailhead-foundry.services.ai.azure.com/api/projects/rental-assistant",
            "https://trailhead-foundry.services.ai.azure.com/api/projects/rental-assistant/"):
    try:
        print("OK   ", MOD.parse_project_endpoint(url))
    except ValueError as error:
        print("ERROR", error)
