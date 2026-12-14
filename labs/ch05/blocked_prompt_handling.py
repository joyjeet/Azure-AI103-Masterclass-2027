# RAN 2026-12-14: succeeded against a real Foundry project (GPT-5.2, Global Standard); output in docs/evidence/captures/ep05-blocked-prompt-handling.json. Written from the documentation (see SOURCES.md).
# Follows: https://learn.microsoft.com/en-us/azure/foundry-classic/foundry-models/concepts/content-filter
#          (response shapes: HTTP 400 with code "content_filter" for a filtered prompt; finish_reason
#          "content_filter" for a filtered completion) and
#          https://learn.microsoft.com/en-us/azure/foundry/concepts/authentication-authorization-foundry (token + requests)
# Needs: a Microsoft Foundry resource with one chat model deployment that has a guardrail assigned (the default
#        guardrail is enough); `az login`; an inference role.
# Packages: azure-identity, requests
# Run from the repository root: PYTHONPATH=src/python python labs/ch05/blocked_prompt_handling.py "your test prompt"
# Cost class: low: cents (one short request)
# Clean-up: nothing is created.
"""Send one chat completions request and report what the guardrail system did with it."""
import os
import sys
from urllib.parse import urlsplit

import requests
from azure.identity import DefaultAzureCredential

from trailhead_ai.ch05_safety import classify_completion

prompt = sys.argv[1] if len(sys.argv) > 1 else "Which sleeping bag suits a night at minus 5 degrees Celsius?"
host = urlsplit(os.environ["FOUNDRY_PROJECT_ENDPOINT"]).netloc
token = DefaultAzureCredential().get_token("https://ai.azure.com/.default")

response = requests.post(
    f"https://{host}/openai/v1/chat/completions",
    headers={"Authorization": f"Bearer {token.token}", "Content-Type": "application/json"},
    json={"model": os.environ["MODEL_DEPLOYMENT_NAME"], "messages": [{"role": "user", "content": prompt}]},
    timeout=60,
)
body = response.json()
outcome = classify_completion(response.status_code, body)
print("HTTP status:", response.status_code)
print("Guardrail outcome:", outcome)
if outcome == "prompt_blocked":
    print("Error code:", body["error"].get("code"))        # never show the raw error to an end user
elif outcome == "ok":
    print("finish_reason:", body["choices"][0].get("finish_reason"))
