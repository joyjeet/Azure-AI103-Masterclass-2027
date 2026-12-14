# RAN 2026-12-14: succeeded against a real Foundry project (GPT-5.2, Global Standard); output in docs/evidence/captures/ep03-chat-and-stream.json. Written from the documentation (see SOURCES.md).
#
# Chapter 3 lab: a two-turn conversation and a streamed answer. The second turn passes the id of
# the first response, so the service supplies the earlier turn and you send only the new message.
# Exam objective D2.5 (integrate generative workflows into applications by using Foundry SDKs).
#
# Follows "Use the Azure OpenAI Responses API" (sections on chaining responses and streaming):
#   https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/responses
#
# Resources: the Foundry project and the model deployment from chapter 2.
# Cost class: low: cents (three short requests per run).
# Clean-up: the two stored responses are deleted at the end of the script. When you finish the chapter:
#   az group delete --name <your-lab-resource-group> --yes --no-wait
#
# Setup:  pip install "azure-ai-projects>=2.3.0"  and  az login
# Environment (see .env.example): FOUNDRY_PROJECT_ENDPOINT, MODEL_DEPLOYMENT_NAME
import os

from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential

INSTRUCTIONS = "You answer questions about Trailhead Gear Rentals in one short sentence."
deployment_name = os.environ["MODEL_DEPLOYMENT_NAME"]

with (
    DefaultAzureCredential() as credential,
    AIProjectClient(endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"], credential=credential) as project_client,
    project_client.get_openai_client() as openai_client,
):
    first_response = openai_client.responses.create(
        model=deployment_name,
        instructions=INSTRUCTIONS,
        input="Which tent fits two people and a dog? Context: the Basecamp 4-person tent is recommended.",
    )
    print(f"Turn 1: {first_response.output_text}")

    # Turn 2 sends only the new message. The model sees turn 1 through previous_response_id.
    second_response = openai_client.responses.create(
        model=deployment_name,
        instructions=INSTRUCTIONS,
        previous_response_id=first_response.id,
        input="Why not the smaller one? Context: the Ridgeline 2-person tent has no spare floor space.",
    )
    print(f"Turn 2: {second_response.output_text}")

    # Streaming: print the text as it is generated instead of waiting for the whole answer.
    stream = openai_client.responses.create(
        model=deployment_name,
        instructions=INSTRUCTIONS,
        input="List three things to check before returning a rented tent.",
        stream=True,
    )
    print("Streamed: ", end="")
    for event in stream:
        if event.type == "response.output_text.delta":
            print(event.delta, end="", flush=True)
    print()

    for stored in (first_response, second_response):
        openai_client.responses.delete(stored.id)
    print("Stored responses deleted")
