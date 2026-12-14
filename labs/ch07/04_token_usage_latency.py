# NOT YET RUN: written from the documentation on 2026-12-14; no Azure resource was used. Run and capture during production.
# Follows: https://learn.microsoft.com/en-us/azure/foundry/quickstarts/get-started-code (responses.create)
#          https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/reasoning (usage object, reasoning tokens)
#          https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/latency (TTLT = TTFT + TBT x tokens generated)
# Needs: a Microsoft Foundry project with one chat model deployment; `az login`; a role that allows inference.
# Packages: azure-ai-projects, azure-identity, openai
# Cost class: low: cents (three short model calls)
# Clean-up: nothing is created.
"""Token analytics for three requests: read each usage object, add them up, and time each call."""
import os
import sys
import time
from pathlib import Path

from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src" / "python"))
from trailhead_ai.ch07_evaluation import usage_totals  # noqa: E402  (offline helper, tested locally)

project = AIProjectClient(endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"], credential=DefaultAzureCredential())
openai = project.get_openai_client()

prompts = [
    "Answer in five words: what is a deposit?",
    "Answer in one sentence: what is a deposit?",
    "Explain in about 150 words why rental shops ask for a deposit.",
]

usages = []
for prompt in prompts:
    started = time.perf_counter()
    response = openai.responses.create(model=os.environ["MODEL_DEPLOYMENT_NAME"], input=prompt)
    elapsed_ms = (time.perf_counter() - started) * 1000
    usage = response.usage.model_dump()
    usages.append(usage)
    reasoning = (usage.get("output_tokens_details") or {}).get("reasoning_tokens", 0)
    print(
        f"input={usage['input_tokens']} output={usage['output_tokens']} reasoning={reasoning} "
        f"client_time_ms={elapsed_ms:.0f}"
    )

print(usage_totals(usages))
