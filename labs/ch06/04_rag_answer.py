# NOT YET RUN: written from the documentation on 2026-12-14; no Azure resource was used. Run and capture during production.
# Follows: github.com/Azure-Samples/azure-search-classic-rag, quickstarts/python/Quickstart-rag.ipynb
#          (classic RAG: search, format the sources, send one grounded prompt to a chat model)
#          https://learn.microsoft.com/en-us/azure/foundry/quickstarts/get-started-code (project client, responses.create)
# Needs: the loaded index from 02_embed_and_upload.py; a chat model deployment in the Foundry project;
#        an embedding deployment; `az login`; Search Index Data Reader; a role that allows inference (chapter 4).
# Packages: azure-ai-projects, openai, azure-identity, azure-search-documents
# Cost class: low: cents (one query embedding and one short model call)
# Clean-up: nothing is created.
"""Classic RAG in one file: retrieve with a hybrid semantic query, augment the prompt, generate the answer."""
import os
import sys
from pathlib import Path

from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential, get_bearer_token_provider
from azure.search.documents import SearchClient
from azure.search.documents.models import VectorizedQuery
from openai import OpenAI

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src" / "python"))
from trailhead_ai.ch06_retrieval import Chunk, build_grounded_prompt  # noqa: E402

credential = DefaultAzureCredential()
query = sys.argv[1] if len(sys.argv) > 1 else "What does it cost if I return a tent one day late?"

# Retrieve
token_provider = get_bearer_token_provider(credential, "https://ai.azure.com/.default")
embeddings_client = OpenAI(base_url=os.environ["AZURE_OPENAI_ENDPOINT"], api_key=token_provider)
embedding = embeddings_client.embeddings.create(model=os.environ["EMBEDDING_DEPLOYMENT_NAME"], input=query)
search_client = SearchClient(
    endpoint=os.environ["AZURE_SEARCH_ENDPOINT"],
    index_name=os.getenv("AZURE_SEARCH_INDEX", "trailhead-docs"),
    credential=credential,
)
search_results = search_client.search(
    search_text=query,
    vector_queries=[
        VectorizedQuery(vector=embedding.data[0].embedding, k_nearest_neighbors=5, fields="chunk_vector")
    ],
    select=["id", "title", "chunk", "source"],
    query_type="semantic",
    semantic_configuration_name="trailhead-semantic-config",
    top=3,
)
sources = [Chunk(id=d["id"], source=d["source"], title=d["title"], text=d["chunk"]) for d in search_results]

# Augment
prompt = build_grounded_prompt(query, sources)

# Generate
project = AIProjectClient(endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"], credential=credential)
openai = project.get_openai_client()
response = openai.responses.create(model=os.environ["MODEL_DEPLOYMENT_NAME"], input=prompt)

print("Sources sent to the model:", [s.id for s in sources])
print(f"Response output: {response.output_text}")
