# NOT YET RUN: written from the documentation on 2026-12-14; no Azure resource was used. Run and capture during production.
# Follows: https://learn.microsoft.com/en-us/azure/ai-services/content-understanding/quickstart/use-rest-api (Python, Image tab)
#          https://learn.microsoft.com/en-us/azure/ai-services/content-understanding/tutorial/create-custom-analyzer (Python, Image tab)
#          https://github.com/Azure/azure-sdk-for-python/tree/main/sdk/contentunderstanding/azure-ai-contentunderstanding/samples
#          (sample_analyze_binary.py, sample_create_analyzer.py)
# Resources: a Microsoft Foundry resource in a region that supports Content Understanding, with the model deployment
#            defaults configured for Content Understanding (see "Models and deployments" in the documentation).
# Cost class: low: cents (two image analyses and one analyzer creation).
# Clean-up: the script deletes the custom analyzer it creates. Delete the model deployments when you finish the course.
"""Describe one photo with a prebuilt analyzer, then extract visual characteristics with a custom image analyzer."""
import os
import time

from azure.ai.contentunderstanding import ContentUnderstandingClient
from azure.ai.contentunderstanding.models import (
    ContentAnalyzer,
    ContentFieldDefinition,
    ContentFieldSchema,
    ContentFieldType,
    GenerationMethod,
)
from azure.identity import DefaultAzureCredential

endpoint = os.environ["CONTENTUNDERSTANDING_ENDPOINT"]
completion_model = os.environ["CU_COMPLETION_MODEL"]       # a model NAME that Content Understanding supports
image_path = os.environ["IMAGE_PATH"]

client = ContentUnderstandingClient(endpoint=endpoint, credential=DefaultAzureCredential())
with open(image_path, "rb") as image_file:
    image_bytes = image_file.read()

# 1. Prebuilt analyzer: a one-paragraph description, no schema to write.
result = client.begin_analyze_binary(analyzer_id="prebuilt-imageSearch", binary_input=image_bytes).result()
summary = result.contents[0].fields.get("Summary")
print("prebuilt-imageSearch summary:", summary.value if summary else "(no Summary field)")

# 2. Custom analyzer: the fields are the visual characteristics the returns desk needs.
field_schema = ContentFieldSchema(
    name="gear_photo_schema",
    description="Visual characteristics of a photo of returned rental gear",
    fields={
        "GearType": ContentFieldDefinition(
            type=ContentFieldType.STRING,
            method=GenerationMethod.CLASSIFY,
            description="The main item in the photo",
            enum=["tent", "sleeping bag", "stove", "backpack", "other"],
        ),
        "Condition": ContentFieldDefinition(
            type=ContentFieldType.STRING,
            method=GenerationMethod.CLASSIFY,
            description="Visible condition of the main item",
            enum=["clean", "dirty", "damaged"],
        ),
        "VisibleDamage": ContentFieldDefinition(
            type=ContentFieldType.STRING,
            method=GenerationMethod.GENERATE,
            description="Which part is damaged and where it is in the photo. Empty if no damage is visible.",
        ),
    },
)
analyzer_id = f"trailhead_gear_photo_{int(time.time())}"
analyzer = ContentAnalyzer(
    base_analyzer_id="prebuilt-image",
    description="Classifies returned rental gear photos and describes visible damage",
    field_schema=field_schema,
    models={"completion": completion_model},
)
client.begin_create_analyzer(analyzer_id=analyzer_id, resource=analyzer).result()
try:
    result = client.begin_analyze_binary(analyzer_id=analyzer_id, binary_input=image_bytes).result()
    for name, field in result.contents[0].fields.items():
        print(f"{name}: {field.value}")
finally:
    client.delete_analyzer(analyzer_id=analyzer_id)
    print("deleted analyzer", analyzer_id)
