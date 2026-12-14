# RAN 2026-12-14: succeeded against a real Foundry project (GPT-5.2, Global Standard); output in docs/evidence/captures/ep04-keyless-token-provider.json. Written from the documentation (see SOURCES.md).
# Follows: https://learn.microsoft.com/en-us/azure/foundry/foundry-models/how-to/configure-entra-id
#          (section "Use Microsoft Entra ID in your code", Python tab)
# Needs: a Microsoft Foundry resource with one model deployment; `az login`; the role named on that page for
#        inference on the Foundry resource. Owner or Contributor alone do not grant inference access.
# Packages: openai, azure-identity
# Cost class: low: cents (one short request)
# Clean-up: nothing is created.
"""Keyless call with the OpenAI client: `api_key` receives a token provider (a callable), not a key."""
import os
from urllib.parse import urlsplit

from azure.identity import DefaultAzureCredential, get_bearer_token_provider
from openai import OpenAI

# The project endpoint looks like https://<resource>.services.ai.azure.com/api/projects/<project>.
# The OpenAI-compatible route of the same resource is https://<resource>.services.ai.azure.com/openai/v1/.
host = urlsplit(os.environ["FOUNDRY_PROJECT_ENDPOINT"]).netloc

token_provider = get_bearer_token_provider(
    DefaultAzureCredential(),
    "https://ai.azure.com/.default",
)
client = OpenAI(
    base_url=f"https://{host}/openai/v1/",
    api_key=token_provider,
)
response = client.responses.create(
    model=os.environ["MODEL_DEPLOYMENT_NAME"],
    input="Name one reason to prefer keyless authentication.",
)
print(response.output_text)
