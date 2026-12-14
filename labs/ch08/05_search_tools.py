# NOT YET RUN: written from the documentation on 2026-12-14; no Azure resource was used. Run and capture during production.
# Follows: https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/ai-search (page date 2026-12-11)
#          https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/foundry-iq-connect (page date 2026-12-11)
# Resources: a Microsoft Foundry project, one chat model deployment, the search service and index from chapter 6,
#            and a project connection to it. For --mode kb: a knowledge base on that service and a RemoteTool
#            project connection that targets the knowledge base MCP endpoint (see the second page above).
# Extra environment variables: SEARCH_CONNECTION_NAME, SEARCH_INDEX_NAME (mode index);
#            KNOWLEDGE_BASE_NAME, KNOWLEDGE_BASE_CONNECTION_NAME, KNOWLEDGE_BASE_API_VERSION (mode kb).
# Cost class: medium: under 5 USD (the search service is billed while it exists, even when idle).
# Clean-up: the script deletes the agent version. Delete the search service when you finish chapter 6 to 9.
"""Connect the retrieval pipeline of chapter 6 to the agent: a search index tool, or a knowledge base over MCP."""
import argparse
import os

from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import (
    AISearchIndexResource,
    AzureAISearchTool,
    AzureAISearchToolResource,
    MCPTool,
    PromptAgentDefinition,
)
from azure.identity import DefaultAzureCredential

INSTRUCTIONS = (
    "You are the rental assistant of Trailhead Gear Rentals. "
    "You must use the search tool to answer every policy question and cite the source document. "
    "If the tool returns nothing that answers the question, reply: I don't know."
)


def index_tool(project: AIProjectClient) -> AzureAISearchTool:
    """A tool that queries one search index through a project connection."""
    connection = project.connections.get(os.environ["SEARCH_CONNECTION_NAME"])
    return AzureAISearchTool(
        azure_ai_search=AzureAISearchToolResource(
            indexes=[
                AISearchIndexResource(
                    project_connection_id=connection.id,
                    index_name=os.environ["SEARCH_INDEX_NAME"],
                    # query_type and top_k are optional. The documented defaults are
                    # vector_semantic_hybrid and 5. The documentation sample sets
                    # query_type=AzureAISearchQueryType.SIMPLE for a keyword-only query.
                ),
            ]
        )
    )


def knowledge_base_tool() -> MCPTool:
    """A knowledge base is reached through its MCP endpoint. Only knowledge_base_retrieve is allowed."""
    endpoint = (
        f"{os.environ['AZURE_SEARCH_ENDPOINT']}/knowledgebases/{os.environ['KNOWLEDGE_BASE_NAME']}"
        f"/mcp?api-version={os.environ['KNOWLEDGE_BASE_API_VERSION']}"
    )
    return MCPTool(
        server_label="knowledge-base",
        server_url=endpoint,
        require_approval="never",  # read-only retrieval from your own service
        allowed_tools=["knowledge_base_retrieve"],
        project_connection_id=os.environ["KNOWLEDGE_BASE_CONNECTION_NAME"],
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["index", "kb"], default="index")
    args = parser.parse_args()
    with AIProjectClient(
        endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"],
        credential=DefaultAzureCredential(),
    ) as project:
        tool = index_tool(project) if args.mode == "index" else knowledge_base_tool()
        agent = project.agents.create_version(
            agent_name="trailhead-search-assistant",
            definition=PromptAgentDefinition(
                model=os.environ["MODEL_DEPLOYMENT_NAME"],
                instructions=INSTRUCTIONS,
                tools=[tool],
            ),
        )
        with project.get_openai_client(agent_name=agent.name) as openai:
            response = openai.responses.create(
                tool_choice="required",  # the model must call a tool before it answers
                input="How late can I return gear before a late fee applies, and how is the fee calculated?",
            )
            for item in response.output:
                if item.type == "message":
                    for annotation in item.content[-1].annotations:
                        if annotation.type == "url_citation":
                            print(f"[Citation] {annotation.url}")
            print(response.output_text)
        project.agents.delete_version(agent_name=agent.name, agent_version=agent.version)


if __name__ == "__main__":
    main()
