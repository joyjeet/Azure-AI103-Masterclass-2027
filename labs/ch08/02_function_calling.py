# NOT YET RUN: written from the documentation on 2026-12-14; no Azure resource was used. Run and capture during production.
# Follows: https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/function-calling (page date 2026-12-05)
# Resources: a Microsoft Foundry project and one chat model deployment. Sign in with `az login`.
# Cost class: low: cents (a few short model calls).
# Clean-up: the script deletes the conversation and the agent version it created.
"""Give the rental assistant two function tools. The model asks; this program runs the functions."""
import os

import ch08_lab_paths  # noqa: F401  (makes trailhead_ai and the exercise solution importable)

from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import FunctionTool, PromptAgentDefinition, Tool
from azure.identity import DefaultAzureCredential

from ch08_tool_dispatch_solution import dispatch_function_calls  # the chapter exercise; this is the checked solution
from trailhead_ai.ch08_agent_tools import AGENT_INSTRUCTIONS, TOOL_SCHEMAS, validate_tool_schema

AGENT_NAME = "trailhead-rental-assistant"
MAX_ROUNDS = 5  # a safeguard: stop if the model keeps asking for tools

for schema in TOOL_SCHEMAS:
    problems = validate_tool_schema(schema)
    if problems:
        raise SystemExit(f"{schema.get('name')}: {problems}")

tools: list[Tool] = [
    FunctionTool(
        name=schema["name"],
        description=schema["description"],
        parameters=schema["parameters"],
        strict=schema["strict"],
    )
    for schema in TOOL_SCHEMAS
]

with AIProjectClient(
    endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"],
    credential=DefaultAzureCredential(),
) as project:
    agent = project.agents.create_version(
        agent_name=AGENT_NAME,
        definition=PromptAgentDefinition(
            model=os.environ["MODEL_DEPLOYMENT_NAME"],
            instructions=AGENT_INSTRUCTIONS,
            tools=tools,
        ),
    )
    with project.get_openai_client(agent_name=agent.name) as openai:
        conversation = openai.conversations.create()
        response = openai.responses.create(
            conversation=conversation.id,
            input="I am a member. What does the Cove kayak (TG-KAYAK-1) cost for 7 days, and what is the deposit?",
        )
        # The documentation sample handles one round. This loop repeats it while the model asks for functions.
        for _ in range(MAX_ROUNDS):
            calls = [item.model_dump() for item in response.output if item.type == "function_call"]
            if not calls:
                break
            for call in calls:
                print(f"[function_call] {call['name']}({call['arguments']})")
            # One function_call_output per call_id, all in a single request, in the same conversation.
            response = openai.responses.create(
                conversation=conversation.id,
                input=dispatch_function_calls(calls),
            )
        print(f"Agent response: {response.output_text}")
        openai.conversations.delete(conversation_id=conversation.id)
    project.agents.delete_version(agent_name=agent.name, agent_version=agent.version)
