# NOT YET RUN: written from the documentation on 2026-12-14; no Azure resource was used. Run and capture during production.
# Follows: https://github.com/Azure/azure-sdk-for-python/blob/main/sdk/textanalytics/azure-ai-textanalytics/README.md
#          https://learn.microsoft.com/en-us/azure/ai-services/language-service/personally-identifiable-information/quickstart
#          https://learn.microsoft.com/en-us/azure/ai-services/language-service/sentiment-opinion-mining/quickstart
# Needs: a Foundry resource (or an Azure Language resource) and the Cognitive Services User role for your account.
#        pip install azure-ai-textanalytics azure-identity ; az login (do not use --pre: the 6.0 beta has a different API)
# Environment: LANGUAGE_ENDPOINT, for example https://<resource-name>.cognitiveservices.azure.com/
# Cost class: free tier possible (three small text requests).
# Clean-up: nothing is created.
# Note: the documentation lists sentiment analysis among the legacy capabilities with a retirement date; PII detection
#       and named entity recognition are core capabilities. See labs/ch12/SOURCES.md.
import os

from azure.ai.textanalytics import TextAnalyticsClient
from azure.identity import DefaultAzureCredential

client = TextAnalyticsClient(os.environ["LANGUAGE_ENDPOINT"], credential=DefaultAzureCredential())

documents = [
    "Mara Lindqvist returned the Cove kayak in Bergen on Friday. Call her on 555-0100 about the 42 euro refund.",
    "The pick-up was quick and the staff were friendly. The tent poles were fragile, however.",
]

# 1. Prebuilt named entity recognition
for entity in client.recognize_entities(documents=documents)[0].entities:
    print("ENTITY", entity.text, entity.category, entity.subcategory, round(entity.confidence_score, 2))

# 2. PII detection: entities plus a redacted copy of the text
pii = [doc for doc in client.recognize_pii_entities(documents, language="en") if not doc.is_error][0]
print("REDACTED", pii.redacted_text)
for entity in pii.entities:
    print("PII", entity.category, entity.offset, entity.length)

# 3. Sentiment with opinion mining: document label, sentence labels, targets and assessments
result = client.analyze_sentiment(documents, show_opinion_mining=True)
for doc in [doc for doc in result if not doc.is_error]:
    print("SENTIMENT", doc.sentiment, doc.confidence_scores.positive, doc.confidence_scores.neutral, doc.confidence_scores.negative)
    for sentence in doc.sentences:
        for mined_opinion in sentence.mined_opinions:
            target = mined_opinion.target
            print("  TARGET", target.text, target.sentiment, [a.text for a in mined_opinion.assessments])
