# NOT YET RUN: written from the documentation on 2026-12-14; no Azure resource was used. Run and capture during production.
# Follows: https://learn.microsoft.com/en-us/azure/ai-services/translator/text-translation/2026-06-06/translate-api
#          https://learn.microsoft.com/en-us/azure/ai-services/translator/how-to/microsoft-entra-id-auth
# Needs: a Foundry resource (LLM translation needs a Foundry resource and a chat model deployment) and the
#        Cognitive Services User role for your account. pip install azure-identity ; az login
# Environment: TRANSLATOR_ENDPOINT = the custom domain endpoint, https://<resource-name>.cognitiveservices.azure.com
#              MODEL_DEPLOYMENT_NAME (only for the second call)
# Cost class: low: cents (NMT is billed by characters, LLM translation by tokens).
# Clean-up: nothing is created.
import json
import os
import urllib.request

from azure.identity import DefaultAzureCredential

from trailhead_ai.ch12_text_analysis import build_translate_request, parse_translate_response

URL = os.environ["TRANSLATOR_ENDPOINT"].rstrip("/") + "/translator/text/translate?api-version=2026-06-06"
TOKEN = DefaultAzureCredential().get_token("https://cognitiveservices.azure.com/.default").token


def translate(body):
    request = urllib.request.Request(
        URL,
        data=json.dumps(body).encode("utf-8"),
        headers={"Authorization": f"Bearer {TOKEN}", "Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(request) as reply:
        return json.load(reply)


TEXT = ["Tents must be returned dry. A wet tent incurs a drying fee of 12 euros."]

# 1. Neural machine translation: no deploymentName, so the reserved "general" system is used.
print("NMT", parse_translate_response(translate(build_translate_request(TEXT, ["de", "fr"]))))

# 2. LLM translation: name a model deployment in the target and ask for a formal tone.
llm_body = build_translate_request(TEXT, ["de"], source="en", deployment=os.environ["MODEL_DEPLOYMENT_NAME"], tone="formal")
print("LLM", parse_translate_response(translate(llm_body)))
