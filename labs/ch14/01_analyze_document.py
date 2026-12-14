# NOT YET RUN: written from the documentation on 2026-12-14; no Azure resource was used. Run and capture during production.
# Follows: https://learn.microsoft.com/en-us/azure/ai-services/content-understanding/quickstart/use-rest-api (Python client library)
#          https://github.com/Azure/azure-sdk-for-python/blob/main/sdk/contentunderstanding/azure-ai-contentunderstanding/README.md
# Needs: a Microsoft Foundry resource in a region that supports Content Understanding, with the default model
#        deployments configured (the README's one-time set-up), and the Cognitive Services User role for your account.
#        pip install --pre azure-ai-contentunderstanding ; pip install azure-identity ; az login (--pre installs the beta for the preview API; without it you get the GA package, 1.1.0 on 2026-12-14)
# Environment: CONTENTUNDERSTANDING_ENDPOINT (the name used by the quickstart)
# Cost class: low: cents (one sample invoice analysed twice).
# Clean-up: nothing is created by this script.
import os

from azure.ai.contentunderstanding import ContentUnderstandingClient
from azure.ai.contentunderstanding.models import AnalysisInput
from azure.identity import DefaultAzureCredential

client = ContentUnderstandingClient(endpoint=os.environ["CONTENTUNDERSTANDING_ENDPOINT"], credential=DefaultAzureCredential())

# The public sample invoice used by the quickstart
invoice_url = (
    "https://raw.githubusercontent.com/"
    "Azure-Samples/"
    "azure-ai-content-understanding-assets/"
    "main/document/invoice.pdf"
)

# 1. Clean representation for RAG: the RAG analyzer returns Markdown with layout, tables and figure descriptions.
poller = client.begin_analyze(analyzer_id="prebuilt-documentSearch", inputs=[AnalysisInput(url=invoice_url)])
content = poller.result().contents[0]
print(content.markdown[:800])

# 2. Field extraction: a domain analyzer returns typed fields with confidence and source.
poller = client.begin_analyze(analyzer_id="prebuilt-invoice", inputs=[AnalysisInput(url=invoice_url)])
document_content = poller.result().contents[0]
for name in ("CustomerName", "InvoiceDate"):
    field = document_content.fields.get(name)
    if field:
        print(f"{name}: {field.value}")
        if field.confidence:
            print(f"  Confidence: {field.confidence:.2f}")
        print(f"  Source: {field.source or 'N/A'}")
