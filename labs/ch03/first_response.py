# RAN 2026-12-14: succeeded against a real Foundry project (GPT-5.2, Global Standard); output in docs/evidence/captures/ep03-first-response.json. Written from the documentation (see SOURCES.md).
#
# Chapter 3 lab: your first generative app. One request with instructions, a prompt built from
# components, two generation parameters, and the three checks every app needs: blocked input,
# incomplete status and token usage. Exam objectives D2.1, D2.5 and D2.13.
#
# Follows:
#   Quickstart "Get started with Microsoft Foundry SDK" (Chat with a model)
#     https://learn.microsoft.com/en-us/azure/foundry/quickstarts/get-started-code
#   "Use the Azure OpenAI Responses API" (Detect blocked input)
#     https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/responses
#   "Azure OpenAI reasoning models" (Allocate space for reasoning; usage fields)
#     https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/reasoning
#
# Resources: the Foundry project and the model deployment from chapter 2. You need the Foundry User role.
# Cost class: low: cents (one short request per run).
# Clean-up: nothing is created by this script. When you finish the chapter:
#   az group delete --name <your-lab-resource-group> --yes --no-wait
#
# Setup:  pip install "azure-ai-projects>=2.3.0"  and  az login
# Environment (see .env.example): FOUNDRY_PROJECT_ENDPOINT, MODEL_DEPLOYMENT_NAME
# Run from the repository root:  PYTHONPATH=src/python:solutions/ch03 python labs/ch03/first_response.py
import os

from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential
from openai import BadRequestError

from ch03_request_solution import build_request
from trailhead_ai.ch03_generation import PromptParts

parts = PromptParts(
    instructions="You answer questions about Trailhead Gear Rentals. Use only the context. Answer in one sentence.",
    primary_content="Is fuel included with the stove?",
    examples=(("Do you deliver?", "Yes, within 25 km of a shop for a flat fee."),),
    supporting_content="Fuel canisters are sold separately because they cannot be returned.",
    cue="Answer:",
)
# If your deployment is a reasoning model, remove temperature: many reasoning models reject it.
request = build_request(os.environ["MODEL_DEPLOYMENT_NAME"], parts, temperature=0.2, max_output_tokens=300)

with (
    DefaultAzureCredential() as credential,
    AIProjectClient(endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"], credential=credential) as project_client,
    project_client.get_openai_client() as openai_client,
):
    try:
        response = openai_client.responses.create(**request)
    except BadRequestError as error:
        if error.code == "content_filter":
            print("The prompt was blocked by a guardrail.")
            raise SystemExit(1)
        raise

    if response.status == "incomplete":
        print(f"Incomplete response: {response.incomplete_details.reason}")
    print(f"Response output: {response.output_text}")
    print(f"Tokens: input {response.usage.input_tokens}, output {response.usage.output_tokens}")
