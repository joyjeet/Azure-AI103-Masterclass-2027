# NOT YET RUN: written from the documentation on 2026-12-14; no Azure resource was used. Run and capture during production.
# Follows: https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/embeddings (embeddings.create, keyless)
#          https://learn.microsoft.com/en-us/azure/search/search-get-started-vector?pivots=python (upload_documents)
# Needs: the index from 01_create_index.py; an embedding model deployment; `az login`; a role that allows
#        inference on the Foundry resource (chapter 4) and Search Index Data Contributor on the search service.
#        AZURE_OPENAI_ENDPOINT is the OpenAI v1 endpoint of the resource, for example
#        https://<your-resource>.openai.azure.com/openai/v1/ . The documentation says the project endpoint
#        does not route embedding requests, so this script uses the OpenAI client directly.
# Packages: openai, azure-identity, azure-search-documents
# Cost class: low: cents (19 short chunks are embedded once)
# Clean-up: run 06_cleanup.py to delete the index and its documents.
"""The push model: chunk the Trailhead documents locally, embed each chunk, upload the documents."""
import os
import sys
from pathlib import Path

from azure.identity import DefaultAzureCredential, get_bearer_token_provider
from azure.search.documents import SearchClient
from openai import OpenAI

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src" / "python"))
from trailhead_ai.ch06_retrieval import load_corpus  # noqa: E402  (offline helper, tested locally)

credential = DefaultAzureCredential()
token_provider = get_bearer_token_provider(credential, "https://ai.azure.com/.default")
openai = OpenAI(base_url=os.environ["AZURE_OPENAI_ENDPOINT"], api_key=token_provider)
embedding_deployment = os.environ["EMBEDDING_DEPLOYMENT_NAME"]

search_client = SearchClient(
    endpoint=os.environ["AZURE_SEARCH_ENDPOINT"],
    index_name=os.getenv("AZURE_SEARCH_INDEX", "trailhead-docs"),
    credential=credential,
)

documents = []
for chunk in load_corpus():
    response = openai.embeddings.create(model=embedding_deployment, input=chunk.text)
    documents.append(
        {
            "id": chunk.id,
            "parent_id": chunk.source,
            "title": chunk.title,
            "chunk": chunk.text,
            "source": chunk.source,
            "chunk_vector": response.data[0].embedding,
        }
    )

print(f"Embedding dimensions: {len(documents[0]['chunk_vector'])}")
result = search_client.upload_documents(documents=documents)
for r in result:
    print(f"Key: {r.key}, Succeeded: {r.succeeded}, ErrorMessage: {r.error_message}")
