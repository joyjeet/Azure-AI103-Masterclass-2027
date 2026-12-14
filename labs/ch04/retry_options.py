# RAN 2026-12-14: succeeded against a real Foundry project (GPT-5.2, Global Standard); output in docs/evidence/captures/ep04-retry-options.json. Written from the documentation (see SOURCES.md).
# Follows: https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/quota
#          (section "Implement retry logic with exponential backoff", option 1: the SDK's built-in retry)
#          The page shows max_retries and with_options on the AzureOpenAI client; this script applies the same
#          with_options call to the OpenAI-compatible client of the project. Confirm during production.
# Needs: a Microsoft Foundry project with one chat model deployment; `az login`; the Foundry User role.
# Packages: azure-ai-projects, azure-identity, openai
# Cost class: low: cents (a few short requests; lower the deployment's TPM in the portal to see 429 responses)
# Clean-up: set the deployment's TPM back to its earlier value.
"""Let the SDK retry HTTP 429 responses with backoff, and report a 429 that survives every retry."""
import os

import openai as openai_sdk
from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential

project = AIProjectClient(
    endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"],
    credential=DefaultAzureCredential(),
)
client = project.get_openai_client().with_options(max_retries=5)   # the SDK default is two retries

try:
    for n in range(1, 6):
        response = client.responses.create(
            model=os.environ["MODEL_DEPLOYMENT_NAME"],
            input=f"Request {n}: reply with the single word ready.",
        )
        print(n, response.output_text)
except openai_sdk.RateLimitError as err:
    # Read the message before you act: quota, system capacity and a temporary adjustment need different actions.
    print("Still rate limited after the retries:", err)
