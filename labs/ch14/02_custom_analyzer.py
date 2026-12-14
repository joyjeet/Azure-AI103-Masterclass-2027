# NOT YET RUN: written from the documentation on 2026-12-14; no Azure resource was used. Run and capture during production.
# Follows: https://learn.microsoft.com/en-us/azure/ai-services/content-understanding/tutorial/create-custom-analyzer (Python)
#          https://learn.microsoft.com/en-us/azure/ai-services/content-understanding/concepts/analyzer-reference
# Needs: the resource, role and packages of 01_analyze_document.py, and a completion and an embedding model that the
#        base analyzer supports (the model names below are the ones in the tutorial; use the names your resource maps). gpt-5.2 has a listed retirement date of 8 June 2027. Check the supported-models table and use a current model name.
# Environment: CONTENTUNDERSTANDING_ENDPOINT ; DAMAGE_FORM_PATH = a PDF or image of a filled-in damage form that you
#              create yourself with fictional data (no real customer data).
# Cost class: low: cents (one analyzer, one page).
# Clean-up: the script deletes the analyzer at the end.
import os
import time

from azure.ai.contentunderstanding import ContentUnderstandingClient
from azure.ai.contentunderstanding.models import (
    ContentAnalyzer,
    ContentAnalyzerConfig,
    ContentFieldDefinition,
    ContentFieldSchema,
    ContentFieldType,
    GenerationMethod,
)
from azure.identity import DefaultAzureCredential

client = ContentUnderstandingClient(endpoint=os.environ["CONTENTUNDERSTANDING_ENDPOINT"], credential=DefaultAzureCredential())
analyzer_id = f"trailhead_damage_form_{int(time.time())}"

field_schema = ContentFieldSchema(
    name="DamageForm",
    description="Fields of a Trailhead Gear Rentals damage report form",
    fields={
        "BookingNumber": ContentFieldDefinition(
            type=ContentFieldType.STRING,
            method=GenerationMethod.EXTRACT,
            description="Booking number printed after the label Booking",
            estimate_source_and_confidence=True,
        ),
        "TotalFeesEur": ContentFieldDefinition(
            type=ContentFieldType.NUMBER,
            method=GenerationMethod.EXTRACT,
            description="Total fees in euros, the number after the label Total fees",
            estimate_source_and_confidence=True,
        ),
        "DamageType": ContentFieldDefinition(
            type=ContentFieldType.STRING,
            method=GenerationMethod.CLASSIFY,
            description="Main kind of damage in the findings table",
            enum=["wet_tent", "broken_pole", "punctured_pad", "lost_item", "normal_wear", "other"],
        ),
        "Summary": ContentFieldDefinition(
            type=ContentFieldType.STRING,
            method=GenerationMethod.GENERATE,
            description="One sentence summary of the report, facts from the form only",
        ),
    },
)
config = ContentAnalyzerConfig(
    enable_layout=True,
    enable_ocr=True,
    estimate_field_source_and_confidence=True,
    return_details=True,
)
analyzer = ContentAnalyzer(
    base_analyzer_id="prebuilt-document",
    description="Extracts booking, fees and damage type from Trailhead Gear Rentals damage report forms",
    config=config,
    field_schema=field_schema,
    models={"completion": "gpt-5.2", "embedding": "text-embedding-3-large"},
)
client.begin_create_analyzer(analyzer_id=analyzer_id, resource=analyzer).result()
print(f"Analyzer '{analyzer_id}' created")

try:
    with open(os.environ["DAMAGE_FORM_PATH"], "rb") as f:
        poller = client.begin_analyze_binary(analyzer_id=analyzer_id, binary_input=f.read())
    content = poller.result().contents[0]
    for name, field in content.fields.items():
        confidence = f"{field.confidence:.2f}" if field.confidence else "n/a"
        print(f"{name}: {field.value} (confidence {confidence}, source {field.source or 'N/A'})")
finally:
    client.delete_analyzer(analyzer_id=analyzer_id)
    print("Analyzer deleted")
