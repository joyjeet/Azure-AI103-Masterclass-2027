# RAN 2026-12-14: succeeded against a real Foundry project (GPT-5.2, Global Standard); output in docs/evidence/captures/ep04-keyless-project-client.json. Written from the documentation (see SOURCES.md).
# Follows: https://learn.microsoft.com/en-us/azure/foundry/how-to/develop/sdk-overview (project client + OpenAI-compatible client)
# Needs: a Microsoft Foundry project with one chat model deployment; `az login`; the Foundry User role on the
#        Foundry resource for the signed-in identity (role assignments can take up to five minutes to apply).
# Packages: azure-ai-projects, azure-identity, openai
# Cost class: low: cents (one short request)
# Clean-up: nothing is created. Delete the model deployment or the resource group when you finish the chapter.
"""Call a model deployment without any key: the identity from `az login` (or a managed identity) gets a token."""
import os

from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential

project = AIProjectClient(
    endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"],
    credential=DefaultAzureCredential(),
)
openai = project.get_openai_client()
response = openai.responses.create(
    model=os.environ["MODEL_DEPLOYMENT_NAME"],
    input="In one sentence: what does Trailhead Gear Rentals rent out?",
)
print(f"Response output: {response.output_text}")
