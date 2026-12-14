# NOT YET RUN: written from the documentation on 2026-12-14; no Azure resource was used. Run and capture during production.
# Follows: https://learn.microsoft.com/en-us/azure/search/search-get-started-vector?pivots=python
#          https://learn.microsoft.com/en-us/azure/search/search-how-to-define-index-projections (key and parent_id fields)
#          (source notebook: github.com/Azure-Samples/azure-search-python-samples, Quickstart-Vector-Search)
# Needs: an Azure AI Search service (the documentation now calls it Foundry IQ) with role-based access enabled;
#        `az login`; the roles Search Service Contributor, Search Index Data Contributor and Search Index Data
#        Reader for the signed-in identity. Semantic ranker enabled on the service for the semantic configuration.
# Packages: azure-search-documents, azure-identity
# Cost class: free tier possible (one small index; larger data needs Basic or higher)
# Clean-up: run 06_cleanup.py, or delete the index "trailhead-docs" in the Azure portal.
"""Create the Trailhead index: text fields, one vector field, a vector profile and a semantic configuration."""
import os

from azure.identity import DefaultAzureCredential
from azure.search.documents.indexes import SearchIndexClient
from azure.search.documents.indexes.models import (
    HnswAlgorithmConfiguration,
    SearchableField,
    SearchField,
    SearchFieldDataType,
    SearchIndex,
    SemanticConfiguration,
    SemanticField,
    SemanticPrioritizedFields,
    SemanticSearch,
    SimpleField,
    VectorSearch,
    VectorSearchProfile,
)

search_endpoint = os.environ["AZURE_SEARCH_ENDPOINT"]
index_name = os.getenv("AZURE_SEARCH_INDEX", "trailhead-docs")
# Must equal the number of values your embedding deployment returns for one input.
dimensions = int(os.getenv("EMBEDDING_DIMENSIONS", "1536"))

index_client = SearchIndexClient(endpoint=search_endpoint, credential=DefaultAzureCredential())

fields = [
    # The key uses the keyword analyzer and there is a filterable parent_id field: the index projections article
    # requires both when an indexer writes one search document per chunk (lab 05 reuses this index).
    SearchField(name="id", type=SearchFieldDataType.String, key=True, sortable=True, filterable=True,
                facetable=True, analyzer_name="keyword"),
    SimpleField(name="parent_id", type=SearchFieldDataType.String, filterable=True),
    SearchableField(name="title", type=SearchFieldDataType.String, sortable=True),
    SearchableField(name="chunk", type=SearchFieldDataType.String),
    SimpleField(name="source", type=SearchFieldDataType.String, filterable=True, facetable=True),
    SearchField(
        name="chunk_vector",
        type=SearchFieldDataType.Collection(SearchFieldDataType.Single),
        searchable=True,
        vector_search_dimensions=dimensions,
        vector_search_profile_name="trailhead-vector-profile",
    ),
]

vector_search = VectorSearch(
    algorithms=[HnswAlgorithmConfiguration(name="trailhead-hnsw", kind="hnsw")],
    profiles=[VectorSearchProfile(name="trailhead-vector-profile", algorithm_configuration_name="trailhead-hnsw")],
)

semantic_config = SemanticConfiguration(
    name="trailhead-semantic-config",
    prioritized_fields=SemanticPrioritizedFields(
        title_field=SemanticField(field_name="title"),
        content_fields=[SemanticField(field_name="chunk")],
    ),
)

index = SearchIndex(
    name=index_name,
    fields=fields,
    vector_search=vector_search,
    semantic_search=SemanticSearch(configurations=[semantic_config]),
)
result = index_client.create_or_update_index(index)
print(f"{result.name} created")
