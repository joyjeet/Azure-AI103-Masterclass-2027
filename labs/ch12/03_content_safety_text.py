# NOT YET RUN: written from the documentation on 2026-12-14; no Azure resource was used. Run and capture during production.
# Follows: https://learn.microsoft.com/en-us/azure/ai-services/content-safety/quickstart-text
#          https://github.com/Azure/azure-sdk-for-python/blob/main/sdk/contentsafety/azure-ai-contentsafety/README.md
# Needs: a Foundry resource (or a Content Safety resource) and the Cognitive Services User role for your account.
#        pip install azure-ai-contentsafety azure-identity ; az login
# Environment: CONTENT_SAFETY_ENDPOINT, for example https://<resource-name>.cognitiveservices.azure.com/
# Cost class: free tier possible (one text request).
# Clean-up: nothing is created.
import os

from azure.ai.contentsafety import ContentSafetyClient
from azure.ai.contentsafety.models import AnalyzeTextOptions, TextCategory
from azure.core.exceptions import HttpResponseError
from azure.identity import DefaultAzureCredential

client = ContentSafetyClient(os.environ["CONTENT_SAFETY_ENDPOINT"], DefaultAzureCredential())
request = AnalyzeTextOptions(text="If you charge me for that pole I will come to the shop and make you regret it.")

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
    print(f"{category}: severity {result.severity}")

# The API reports severities. It does not block anything. The application decides:
BLOCK_AT = 4
blocked = [item.category for item in response.categories_analysis if item.severity >= BLOCK_AT]
print("route to a human" if blocked else "continue", blocked)
