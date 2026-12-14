# RAN 2026-12-14: succeeded against a real Foundry project (GPT-5.2, Global Standard); output in docs/evidence/captures/ep02-check-connection.json. Written from the documentation (see SOURCES.md).
#
# Chapter 2 lab: connect an application to a Foundry project and prove three things:
# the endpoint and your identity work, a model deployment exists, and one model call succeeds.
# Exam objectives D2.6 (configure an application to connect to a Foundry project) and D1.7.
#
# Follows:
#   Quickstart "Get started with Microsoft Foundry SDK" (Chat with a model)
#     https://learn.microsoft.com/en-us/azure/foundry/quickstarts/get-started-code
#   Official SDK samples for .deployments and .connections
#     https://github.com/Azure/azure-sdk-for-python/tree/main/sdk/ai/azure-ai-projects/samples
#
# Resources: one Microsoft Foundry resource with one project and one model deployment
#   (created in lab steps 2 to 4 with the Azure CLI). You need the Foundry User role on the project.
# Cost class: low: cents (one short request per run; listing deployments and connections is not a model call).
# Clean-up: az group delete --name <your-lab-resource-group> --yes --no-wait
#
# Setup:  pip install "azure-ai-projects>=2.3.0"  and  az login
# Environment (see .env.example): FOUNDRY_PROJECT_ENDPOINT, MODEL_DEPLOYMENT_NAME
import os

from azure.ai.projects import AIProjectClient
from azure.core.exceptions import HttpResponseError
from azure.identity import DefaultAzureCredential

endpoint = os.environ["FOUNDRY_PROJECT_ENDPOINT"]  # https://<resource-name>.services.ai.azure.com/api/projects/<project-name>
deployment_name = os.environ["MODEL_DEPLOYMENT_NAME"]

with (
    DefaultAzureCredential() as credential,  # keyless: the project client supports Microsoft Entra ID only
    AIProjectClient(endpoint=endpoint, credential=credential) as project_client,
):
    try:
        print("Model deployments in this project:")
        for deployment in project_client.deployments.list():
            print(f"  {deployment.name}")

        print("Connections in this project:")
        for connection in project_client.connections.list():
            print(f"  {connection}")
    except HttpResponseError as error:
        # 401 or 403 here usually means: not signed in, wrong tenant, or no Foundry User role.
        print(f"Status code: {error.status_code} ({error.reason})")
        print(error.message)
        raise

    with project_client.get_openai_client() as openai_client:
        response = openai_client.responses.create(
            model=deployment_name,
            input="Reply with the single word: connected",
        )
        print(f"Response output: {response.output_text}")
