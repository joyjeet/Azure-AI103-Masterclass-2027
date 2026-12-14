# RAN 2026-12-14: succeeded against a real Foundry project (GPT-5.2, Global Standard); output in docs/evidence/captures/ep02-openai-v1.json. Written from the documentation (see SOURCES.md).
#
# Chapter 2 lab: call the same Foundry resource through its OpenAI v1 endpoint with the OpenAI SDK,
# still without a key. Use this endpoint for maximum OpenAI compatibility and for embeddings; it does
# not give access to Foundry-specific features such as agents and evaluations.
# Exam objectives D2.6 and D1.6.
#
# Follows "Get started with Microsoft Foundry SDKs and endpoints" (section OpenAI SDK):
#   https://learn.microsoft.com/en-us/azure/foundry/how-to/develop/sdk-overview
#
# Resources: the Foundry resource and model deployment from check_connection.py.
# Cost class: low: cents (one short request per run).
# Clean-up: az group delete --name <your-lab-resource-group> --yes --no-wait
#
# Setup:  pip install "openai>=3.0.0" azure-identity  and  az login
# Environment (see .env.example): FOUNDRY_PROJECT_ENDPOINT, MODEL_DEPLOYMENT_NAME
import os
from urllib.parse import urlsplit

from azure.identity import DefaultAzureCredential, get_bearer_token_provider
from openai import OpenAI

# The resource name is the first label of the project endpoint's host name.
resource_name = urlsplit(os.environ["FOUNDRY_PROJECT_ENDPOINT"]).hostname.split(".")[0]

token_provider = get_bearer_token_provider(
    DefaultAzureCredential(), "https://ai.azure.com/.default"
)

openai = OpenAI(
    base_url=f"https://{resource_name}.openai.azure.com/openai/v1/",
    api_key=token_provider,  # a token provider instead of a key
)
response = openai.responses.create(
    model=os.environ["MODEL_DEPLOYMENT_NAME"],
    input="Reply with the single word: connected",
)
print(f"Response output: {response.output_text}")
