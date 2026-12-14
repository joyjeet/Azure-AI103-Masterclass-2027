# NOT YET RUN: written from the documentation on 2026-12-14; no Azure resource was used. Run and capture during production.
#
# Chapter 1 lab: send the same Trailhead question to two model deployments and compare the
# answers and the token usage. It supports exam objective D1.1 (choose a model for a task).
#
# Follows the official quickstart "Get started with Microsoft Foundry SDK" (Chat with a model):
#   https://learn.microsoft.com/en-us/azure/foundry/quickstarts/get-started-code
# The usage fields (input_tokens, output_tokens, total_tokens) are the documented usage object:
#   https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/reasoning
#
# Resources: one Microsoft Foundry project with two model deployments (for example one larger
#   model and one small language model from the catalog). You need the Foundry User role on the project.
# Cost class: low: cents (two short requests per run).
# Clean-up: delete the second deployment if you created it only for this lab
#   (az cognitiveservices account deployment delete), or delete the lab resource group.
#
# Setup:  pip install "azure-ai-projects>=2.3.0"  and  az login
# Environment (see .env.example): FOUNDRY_PROJECT_ENDPOINT, MODEL_DEPLOYMENT_NAME,
#   and for this lab SMALL_MODEL_DEPLOYMENT_NAME (the name of your second deployment).
import os

from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential

QUESTION = (
    "A customer asks: which Trailhead tent fits two people and a dog? "
    "Answer in one sentence using only this fact: the Basecamp 4-person tent is recommended; "
    "the Ridgeline 2-person tent has no spare floor space."
)

project = AIProjectClient(
    endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"],
    credential=DefaultAzureCredential(),  # keyless: uses your az login identity
)
openai = project.get_openai_client()

for deployment in (os.environ["MODEL_DEPLOYMENT_NAME"], os.environ["SMALL_MODEL_DEPLOYMENT_NAME"]):
    response = openai.responses.create(
        model=deployment,  # the deployment name, not the catalog model name
        input=QUESTION,
    )
    usage = response.usage
    print(f"--- {deployment}")
    print(response.output_text)
    print(f"tokens: input={usage.input_tokens} output={usage.output_tokens} total={usage.total_tokens}")
