# NOT YET RUN: written from the documentation on 2026-12-14; no Azure resource was used. Run and capture during production.
# Follows: https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/model-context-protocol
#          (section "Create an agent in Python with the MCP tool", Prompt agents tab; require_approval reference)
# Needs: a Microsoft Foundry project with one chat model deployment; `az login`; the Foundry User role; a remote
#        MCP server that you trust and a project connection for it. Environment variables: MCP_SERVER_URL,
#        MCP_CONNECTION_NAME. The agent kind and the SDK surface used here may be in preview (allow_preview=True).
# Packages: azure-ai-projects, azure-identity, openai
# Cost class: low: cents (two short model calls)
# Clean-up: the script deletes the conversation and the agent version it creates.
"""Create a prompt agent whose MCP tool calls wait for a person, then approve or reject each call by hand."""
import json
import os

from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import MCPTool, PromptAgentDefinition
from azure.identity import DefaultAzureCredential
from openai.types.responses.response_input_param import McpApprovalResponse, ResponseInputParam

with AIProjectClient(
    endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"],
    credential=DefaultAzureCredential(),
    allow_preview=True,
) as project:
    tool = MCPTool(
        server_label="trailhead-tools",
        server_url=os.environ["MCP_SERVER_URL"],
        require_approval="always",                      # also the default when the value is omitted
        project_connection_id=os.environ["MCP_CONNECTION_NAME"],
    )
    agent = project.agents.create_version(
        agent_name="trailhead-approval-demo",
        definition=PromptAgentDefinition(
            model=os.environ["MODEL_DEPLOYMENT_NAME"],
            instructions="Use MCP tools as needed",
            tools=[tool],
        ),
    )
    print(f"Agent created (id: {agent.id}, name: {agent.name}, version: {agent.version})")

    with project.get_openai_client(agent_name=agent.name) as openai:
        conversation = openai.conversations.create()
        response = openai.responses.create(
            conversation=conversation.id,
            input="Use your tools to answer: which tools can you call for me?",
        )

        input_list: ResponseInputParam = []
        for item in response.output:
            if item.type == "mcp_approval_request" and item.id:
                print("MCP approval requested")
                print(f"  Server: {item.server_label}")
                print(f"  Tool: {getattr(item, 'name', '<unknown>')}")
                print(f"  Arguments: {json.dumps(getattr(item, 'arguments', None), indent=2, default=str)}")
                should_approve = input("Approve this MCP tool call? (y/N): ").strip().lower() == "y"
                input_list.append(
                    McpApprovalResponse(
                        type="mcp_approval_response",
                        approve=should_approve,
                        approval_request_id=item.id,   # the id of the request item, not of the response
                    )
                )

        if input_list:                                  # continue in the SAME conversation
            response = openai.responses.create(conversation=conversation.id, input=input_list)
        print(f"Response: {response.output_text}")
        openai.conversations.delete(conversation_id=conversation.id)

    project.agents.delete_version(agent_name=agent.name, agent_version=agent.version)
    print("Agent deleted")
