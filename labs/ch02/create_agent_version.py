# RAN 2026-12-14: succeeded against a real Foundry project (GPT-5.2, Global Standard); output in docs/evidence/captures/ep02-agent-version.json. Written from the documentation (see SOURCES.md).
#
# Chapter 2 lab: create a version of a prompt agent in the project, send it one question through a
# client bound to the agent, and delete the version again. Exam objective D1.7 (configure model and
# agent deployments). Agent design itself is the topic of chapter 8.
#
# Follows:
#   Quickstart "Get started with Microsoft Foundry SDK" (Create an agent, Chat with an agent)
#     https://learn.microsoft.com/en-us/azure/foundry/quickstarts/get-started-code
#   Official sample sample_agent_basic.py (delete_version in the finally block)
#     https://github.com/Azure/azure-sdk-for-python/blob/main/sdk/ai/azure-ai-projects/samples/agents/sample_agent_basic.py
#
# Resources: the Foundry project and model deployment from check_connection.py. Connect Application
#   Insights to the project first if you want to see agent traces (quickstart "Set up Microsoft Foundry resources").
# Cost class: low: cents (one short agent response per run).
# Clean-up: the script deletes the agent version and the conversation it creates. To remove everything:
#   az group delete --name <your-lab-resource-group> --yes --no-wait
#
# Setup:  pip install "azure-ai-projects>=2.3.0"  and  az login
# Environment (see .env.example): FOUNDRY_PROJECT_ENDPOINT, MODEL_DEPLOYMENT_NAME
import os

from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import PromptAgentDefinition
from azure.identity import DefaultAzureCredential

AGENT_NAME = "trailhead-setup-check"

with (
    DefaultAzureCredential() as credential,
    AIProjectClient(endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"], credential=credential) as project_client,
):
    created_version = None
    try:
        # Each call creates a new version of the agent with this name.
        created_version = project_client.agents.create_version(
            agent_name=AGENT_NAME,
            definition=PromptAgentDefinition(
                model=os.environ["MODEL_DEPLOYMENT_NAME"],
                instructions="You answer questions about Trailhead Gear Rentals in one short sentence.",
            ),
        )
        print(f"Agent created (id: {created_version.id}, name: {created_version.name}, version: {created_version.version})")

        # An OpenAI client pre-bound to the agent: no model parameter is needed in the request.
        with project_client.get_openai_client(agent_name=AGENT_NAME) as openai_client:
            conversation = openai_client.conversations.create()
            response = openai_client.responses.create(
                conversation=conversation.id,
                input="Is fuel included when a customer rents the stove? The FAQ says fuel canisters are sold separately.",
            )
            print(f"Response output: {response.output_text}")
            openai_client.conversations.delete(conversation_id=conversation.id)
    finally:
        if created_version is not None:
            project_client.agents.delete_version(
                agent_name=AGENT_NAME, agent_version=created_version.version, force=True
            )
            print("Agent version deleted")
