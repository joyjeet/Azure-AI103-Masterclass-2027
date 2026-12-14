# NOT YET RUN: written from the documentation on 2026-12-14; no Azure resource was used. Run and capture during production.
# Follows: https://learn.microsoft.com/en-us/azure/search/search-howto-monitor-indexers (Get Indexer Status, token scope)
#          https://learn.microsoft.com/en-us/python/api/azure-search-documents/azure.search.documents.indexes.searchindexclient
#          (get_index_statistics: document count and storage usage)
#          https://learn.microsoft.com/en-us/python/api/azure-search-documents/azure.search.documents.searchclient (get_document_count)
# Needs: the search service, index and indexer from chapter 6 (labs/ch06); `az login`; Search Service Contributor
#        and Search Index Data Reader for the signed-in identity.
# Packages: azure-search-documents, azure-identity (the status call uses the standard library)
# Cost class: free tier possible (read-only calls)
# Clean-up: nothing is created.
"""Index and ingestion health in three read-only calls: document count, index statistics, indexer status."""
import json
import os
import sys
import urllib.request
from pathlib import Path

from azure.identity import DefaultAzureCredential
from azure.search.documents import SearchClient
from azure.search.documents.indexes import SearchIndexClient

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src" / "python"))
from trailhead_ai.ch07_evaluation import indexer_health  # noqa: E402  (offline helper, tested locally)

endpoint = os.environ["AZURE_SEARCH_ENDPOINT"].rstrip("/")
index_name = os.getenv("AZURE_SEARCH_INDEX", "trailhead-docs")
indexer_name = os.getenv("AZURE_SEARCH_INDEXER", "trailhead-ocr-indexer")
credential = DefaultAzureCredential()

# 1. Is the content there? A count that stops growing, or drops, is an ingestion signal.
search_client = SearchClient(endpoint=endpoint, index_name=index_name, credential=credential)
print("document count:", search_client.get_document_count())

# 2. How large is the index?
print("index statistics:", SearchIndexClient(endpoint=endpoint, credential=credential).get_index_statistics(index_name))

# 3. Did the last indexer run succeed, and did any item fail?
token = credential.get_token("https://search.azure.com/.default").token
request = urllib.request.Request(
    f"{endpoint}/indexers('{indexer_name}')/search.status?api-version=2026-10-01",
    headers={"Authorization": f"Bearer {token}"},
)
with urllib.request.urlopen(request) as response:
    status = json.loads(response.read().decode("utf-8"))
print("indexer health:", indexer_health(status))
for error in (status.get("lastResult") or {}).get("errors") or []:
    print("  item error:", json.dumps(error))
