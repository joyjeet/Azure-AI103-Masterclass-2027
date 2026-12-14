# NOT YET RUN: written from the documentation on 2026-12-14; no Azure resource was used. Run and capture during production.
# Follows: https://learn.microsoft.com/en-us/azure/search/search-how-to-integrated-vectorization
#          (REST flow: data source, skillset with Text Split and Azure OpenAI Embedding, indexer; api-version 2026-10-01)
#          https://learn.microsoft.com/en-us/azure/search/cognitive-search-skill-ocr (OCR skill + Text Merge sample)
#          https://learn.microsoft.com/en-us/azure/search/search-how-to-define-index-projections (one-to-many indexing)
#          https://learn.microsoft.com/en-us/azure/search/search-howto-managed-identities-storage (ResourceId connection)
#          https://learn.microsoft.com/en-us/azure/search/search-howto-monitor-indexers (run and status calls)
# Needs: the index from 01_create_index.py (it already has the keyword-analyzed key and parent_id); a blob container with
#        a few scanned PDF or image files; a system-assigned managed identity on the search service with Storage
#        Blob Data Reader on the storage account and access to the embedding deployment; `az login`; Search
#        Service Contributor and Search Index Data Contributor for the signed-in identity.
#        OCR needs an attached billable Foundry resource above 20 documents per indexer per day. This lab stays below.
# Packages: azure-identity (the REST calls use the standard library)
# Environment: AZURE_SEARCH_ENDPOINT, STORAGE_RESOURCE_ID (the storage account's Azure resource id), STORAGE_CONTAINER,
#        AZURE_OPENAI_RESOURCE_URI (endpoint of the resource that hosts the embedding deployment),
#        EMBEDDING_DEPLOYMENT_NAME, EMBEDDING_MODEL_NAME, optional EMBEDDING_DIMENSIONS and AZURE_SEARCH_INDEX.
# Cost class: low: cents (image extraction and embeddings for a handful of pages)
# Clean-up: run 06_cleanup.py (deletes the indexer, skillset, data source and index). Delete the blob container.
"""The pull model: an indexer cracks blobs, runs OCR, merges, chunks, embeds and writes one document per chunk."""
import json
import os
import urllib.request

from azure.identity import DefaultAzureCredential

API_VERSION = "2026-10-01"
base_url = os.environ["AZURE_SEARCH_ENDPOINT"].rstrip("/")
index_name = os.getenv("AZURE_SEARCH_INDEX", "trailhead-docs")
token = DefaultAzureCredential().get_token("https://search.azure.com/.default").token


def call(method: str, path: str, body: dict | None = None) -> dict:
    request = urllib.request.Request(
        f"{base_url}/{path}?api-version={API_VERSION}",
        method=method,
        data=json.dumps(body).encode("utf-8") if body is not None else None,
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {token}"},
    )
    with urllib.request.urlopen(request) as response:
        text = response.read().decode("utf-8")
        print(method, path, response.status)
        return json.loads(text) if text else {}


data_source = {
    "name": "trailhead-scans",
    "type": "azureblob",
    "credentials": {"connectionString": f"ResourceId={os.environ['STORAGE_RESOURCE_ID']}/;"},
    "container": {"name": os.environ["STORAGE_CONTAINER"]},
}

skillset = {
    "name": "trailhead-ocr-skillset",
    "description": "OCR embedded images, merge with the document text, chunk, embed",
    "skills": [
        {
            "@odata.type": "#Microsoft.Skills.Vision.OcrSkill",
            "context": "/document/normalized_images/*",
            "defaultLanguageCode": "en",
            "inputs": [{"name": "image", "source": "/document/normalized_images/*"}],
            "outputs": [{"name": "text"}],
        },
        {
            "@odata.type": "#Microsoft.Skills.Text.MergeSkill",
            "context": "/document",
            "insertPreTag": " ",
            "insertPostTag": " ",
            "inputs": [
                {"name": "text", "source": "/document/content"},
                {"name": "itemsToInsert", "source": "/document/normalized_images/*/text"},
                {"name": "offsets", "source": "/document/normalized_images/*/contentOffset"},
            ],
            "outputs": [{"name": "mergedText", "targetName": "merged_text"}],
        },
        {
            "@odata.type": "#Microsoft.Skills.Text.SplitSkill",
            "context": "/document",
            "textSplitMode": "pages",
            "maximumPageLength": 2000,
            "pageOverlapLength": 500,
            "defaultLanguageCode": "en",
            "inputs": [{"name": "text", "source": "/document/merged_text"}],
            "outputs": [{"name": "textItems", "targetName": "pages"}],
        },
        {
            "@odata.type": "#Microsoft.Skills.Text.AzureOpenAIEmbeddingSkill",
            "context": "/document/pages/*",
            "resourceUri": os.environ["AZURE_OPENAI_RESOURCE_URI"],
            "deploymentId": os.environ["EMBEDDING_DEPLOYMENT_NAME"],
            "modelName": os.environ["EMBEDDING_MODEL_NAME"],
            "dimensions": int(os.getenv("EMBEDDING_DIMENSIONS", "1536")),
            "inputs": [{"name": "text", "source": "/document/pages/*"}],
            "outputs": [{"name": "embedding", "targetName": "chunk_vector"}],
        },
    ],
    "indexProjections": {
        "selectors": [
            {
                "targetIndexName": index_name,
                "parentKeyFieldName": "parent_id",
                "sourceContext": "/document/pages/*",
                "mappings": [
                    {"name": "chunk", "source": "/document/pages/*"},
                    {"name": "chunk_vector", "source": "/document/pages/*/chunk_vector"},
                    {"name": "title", "source": "/document/metadata_storage_name"},
                    {"name": "source", "source": "/document/metadata_storage_name"},
                ],
            }
        ],
        "parameters": {"projectionMode": "skipIndexingParentDocuments"},
    },
}

indexer = {
    "name": "trailhead-ocr-indexer",
    "dataSourceName": data_source["name"],
    "targetIndexName": index_name,
    "skillsetName": skillset["name"],
    "parameters": {
        "configuration": {
            "dataToExtract": "contentAndMetadata",
            "parsingMode": "default",
            "imageAction": "generateNormalizedImages",
        }
    },
}

call("POST", "datasources", data_source)
call("POST", "skillsets", skillset)
call("POST", "indexers", indexer)  # by default an indexer runs immediately when it is created

status = call("GET", f"indexers('{indexer['name']}')/search.status")
last = status.get("lastResult") or {}
print("indexer status:", status.get("status"))
print("last run:", last.get("status"), "processed:", last.get("itemsProcessed"), "failed:", last.get("itemsFailed"))
for problem in (last.get("errors") or []) + (last.get("warnings") or []):
    print("  ", json.dumps(problem))
