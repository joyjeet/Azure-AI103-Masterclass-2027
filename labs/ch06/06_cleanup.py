# NOT YET RUN: written from the documentation on 2026-12-14; no Azure resource was used. Run and capture during production.
# Follows: https://learn.microsoft.com/en-us/azure/search/search-get-started-vector?pivots=python (clean up: delete the index)
# Needs: `az login`; Search Service Contributor on the search service.
# Packages: azure-search-documents, azure-identity
# Cost class: free tier possible (deletes objects; nothing is created)
# Clean-up: this script is the clean-up step for labs 01 to 05. Model deployments and the search service itself
#           are not deleted: remove the resource group in the Azure portal when you finish the course.
"""Delete the objects that the chapter 6 labs created on the search service."""
import os

from azure.core.exceptions import ResourceNotFoundError
from azure.identity import DefaultAzureCredential
from azure.search.documents.indexes import SearchIndexClient, SearchIndexerClient

endpoint = os.environ["AZURE_SEARCH_ENDPOINT"]
credential = DefaultAzureCredential()
index_name = os.getenv("AZURE_SEARCH_INDEX", "trailhead-docs")

indexer_client = SearchIndexerClient(endpoint=endpoint, credential=credential)
for delete, name in (
    (indexer_client.delete_indexer, "trailhead-ocr-indexer"),
    (indexer_client.delete_skillset, "trailhead-ocr-skillset"),
    (indexer_client.delete_data_source_connection, "trailhead-scans"),
    (SearchIndexClient(endpoint=endpoint, credential=credential).delete_index, index_name),
):
    try:
        delete(name)
        print("deleted", name)
    except ResourceNotFoundError:
        print("not found", name)
