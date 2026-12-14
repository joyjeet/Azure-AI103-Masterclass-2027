# NOT YET RUN: written from the documentation on 2026-12-14; no Azure resource was used. Run and capture during production.
# Follows: https://learn.microsoft.com/en-us/azure/ai-services/content-safety/quickstart-text (Python, analyze text)
#          The quickstart signs in with a key. This script uses the Microsoft Entra ID option shown in the SDK README:
#          https://github.com/Azure/azure-sdk-for-python/tree/main/sdk/contentsafety/azure-ai-contentsafety
# Needs: an Azure AI Content Safety resource with a custom subdomain; `az login`; the Cognitive Services User role
#        on that resource; the environment variable CONTENT_SAFETY_ENDPOINT.
# Packages: azure-ai-contentsafety, azure-identity
# Cost class: free tier possible (a few text records)
# Clean-up: nothing is created. Delete the Content Safety resource when you finish the chapter.
"""Moderate one piece of text yourself: ask for a severity per harm category, then decide in your own code."""
import os

from azure.ai.contentsafety import ContentSafetyClient
from azure.ai.contentsafety.models import AnalyzeTextOptions, TextCategory
from azure.core.exceptions import HttpResponseError
from azure.identity import DefaultAzureCredential

client = ContentSafetyClient(os.environ["CONTENT_SAFETY_ENDPOINT"], DefaultAzureCredential())
request = AnalyzeTextOptions(text="The stove is hot after use. Let it cool before you pack it.")

try:
    response = client.analyze_text(request)
except HttpResponseError as e:
    print("Analyze text failed.")
    if e.error:
        print(f"Error code: {e.error.code}")
        print(f"Error message: {e.error.message}")
    raise

for category in (TextCategory.HATE, TextCategory.SELF_HARM, TextCategory.SEXUAL, TextCategory.VIOLENCE):
    result = next(item for item in response.categories_analysis if item.category == category)
    print(f"{category} severity: {result.severity}")

# The API reports severities. It does not block anything: your application decides what to do with them.
