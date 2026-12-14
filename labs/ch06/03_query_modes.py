# NOT YET RUN: written from the documentation on 2026-12-14; no Azure resource was used. Run and capture during production.
# Follows: https://learn.microsoft.com/en-us/azure/search/search-get-started-vector?pivots=python
#          (single vector search, hybrid search, semantic hybrid search)
#          https://learn.microsoft.com/en-us/azure/search/hybrid-search-how-to-query (Python hybrid example)
# Needs: the loaded index from 02_embed_and_upload.py; an embedding deployment for the query vector;
#        Search Index Data Reader; semantic ranker enabled on the search service for the last query.
# Packages: openai, azure-identity, azure-search-documents
# Cost class: low: cents (one query embedding; check the semantic ranker plan of your search service)
# Clean-up: nothing is created.
"""Run the same question four ways: keyword, vector, hybrid (RRF) and hybrid with semantic ranking."""
import os

from azure.identity import DefaultAzureCredential, get_bearer_token_provider
from azure.search.documents import SearchClient
from azure.search.documents.models import VectorizedQuery
from openai import OpenAI

credential = DefaultAzureCredential()
token_provider = get_bearer_token_provider(credential, "https://ai.azure.com/.default")
openai = OpenAI(base_url=os.environ["AZURE_OPENAI_ENDPOINT"], api_key=token_provider)

search_client = SearchClient(
    endpoint=os.environ["AZURE_SEARCH_ENDPOINT"],
    index_name=os.getenv("AZURE_SEARCH_INDEX", "trailhead-docs"),
    credential=credential,
)

query = "Can I get my money back if I cancel?"
embedding = openai.embeddings.create(model=os.environ["EMBEDDING_DEPLOYMENT_NAME"], input=query)
vector_query = VectorizedQuery(
    vector=embedding.data[0].embedding,
    k_nearest_neighbors=5,
    fields="chunk_vector",
)


def show(label, results):
    print(f"--- {label}")
    for result in results:
        reranker = result.get("@search.reranker_score")
        print(f"{result['id']}  score={result['@search.score']:.4f}  reranker={reranker}")


# 1. Keyword only: full-text search over the searchable text fields.
show("keyword", search_client.search(search_text=query, select=["id", "title"], top=3))

# 2. Vector only: nearest neighbours of the query vector.
show("vector", search_client.search(vector_queries=[vector_query], select=["id", "title"], top=3))

# 3. Hybrid: both queries in one request; the service merges the two rankings with RRF.
show(
    "hybrid",
    search_client.search(search_text=query, vector_queries=[vector_query], select=["id", "title"], top=3),
)

# 4. Hybrid + semantic ranking: the merged results are reranked; a reranker score is added.
show(
    "hybrid + semantic",
    search_client.search(
        search_text=query,
        vector_queries=[vector_query],
        select=["id", "title"],
        query_type="semantic",
        semantic_configuration_name="trailhead-semantic-config",
        top=3,
    ),
)
