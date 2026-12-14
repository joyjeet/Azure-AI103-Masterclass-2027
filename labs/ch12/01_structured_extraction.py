# NOT YET RUN: written from the documentation on 2026-12-14; no Azure resource was used. Run and capture during production.
# Follows: https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/structured-outputs (Responses API, responses.parse)
#          https://learn.microsoft.com/en-us/azure/foundry/how-to/develop/sdk-overview (AIProjectClient.get_openai_client)
# Needs: a Microsoft Foundry project with one chat model deployment that supports structured outputs.
#        pip install azure-ai-projects azure-identity openai pydantic ; az login
# Environment: FOUNDRY_PROJECT_ENDPOINT, MODEL_DEPLOYMENT_NAME (see .env.example)
# Cost class: low: cents (one short model call).
# Clean-up: nothing is created. Delete the model deployment when you finish the course.
import os
from typing import Literal, Optional

from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential
from pydantic import BaseModel


class DamageReport(BaseModel):
    sku: Optional[str]                      # optional value: a union with null, still a required field
    damage_type: Literal["wet_tent", "broken_pole", "punctured_pad", "lost_item", "normal_wear", "other"]
    pole_sections: Optional[int]
    customer_tone: Literal["calm", "frustrated", "angry"]
    topics: list[str]
    summary: str


NOTE = (
    "Returned the Ridgeline tent TG-TENT-2 this morning. Two pole sections snapped in the wind on day three "
    "and nobody warned me the poles were this fragile. I expect the fee to be waived."
)
RULES = (
    "You extract damage reports for Trailhead Gear Rentals staff. Use only facts stated in the note. "
    "If the note names no SKU, return null for sku. The summary is one neutral sentence. "
    "Topics are short noun phrases.\n\nNote: "
)

project = AIProjectClient(endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"], credential=DefaultAzureCredential())
openai = project.get_openai_client()

response = openai.responses.parse(
    model=os.environ["MODEL_DEPLOYMENT_NAME"],
    input=RULES + NOTE,
    text_format=DamageReport,               # the SDK sends this as a JSON Schema under text.format
)
report = response.output_parsed            # a DamageReport instance, not a string
print(report)
print("damage_type:", report.damage_type, "| tone:", report.customer_tone)
