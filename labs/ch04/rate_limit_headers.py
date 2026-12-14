# RAN 2026-12-14: succeeded against a real Foundry project (GPT-5.2, Global Standard); output in docs/evidence/captures/ep04-rate-limit-headers.json. Written from the documentation (see SOURCES.md).
# Follows: https://learn.microsoft.com/en-us/azure/foundry/concepts/authentication-authorization-foundry
#          (token with DefaultAzureCredential + requests) and
#          https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/quota (section "Rate limit response headers")
# Needs: a Microsoft Foundry resource with one Azure OpenAI model deployment; `az login`; an inference role.
# Packages: azure-identity, requests
# Run from the repository root with the helper package on the path: PYTHONPATH=src/python python labs/ch04/rate_limit_headers.py
# Cost class: low: cents (one short request)
# Clean-up: nothing is created.
"""Send one request over REST and print the documented rate-limit headers of the response."""
import os
from urllib.parse import urlsplit

import requests
from azure.identity import DefaultAzureCredential

from trailhead_ai.ch04_rate_limits import near_limit, parse_rate_headers

host = urlsplit(os.environ["FOUNDRY_PROJECT_ENDPOINT"]).netloc
token = DefaultAzureCredential().get_token("https://ai.azure.com/.default")

response = requests.post(
    f"https://{host}/openai/v1/responses",
    headers={"Authorization": f"Bearer {token.token}", "Content-Type": "application/json"},
    json={"model": os.environ["MODEL_DEPLOYMENT_NAME"], "input": "Reply with the single word: ready"},
    timeout=60,
)
print("HTTP status:", response.status_code)
for name in ("x-ratelimit-limit-requests", "x-ratelimit-limit-tokens",
             "x-ratelimit-remaining-requests", "x-ratelimit-remaining-tokens", "retry-after-ms"):
    print(f"{name}: {response.headers.get(name)}")

info = parse_rate_headers(response.headers)
print("Near the limit (10% or less left):", near_limit(info))
