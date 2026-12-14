# NOT YET RUN: written from the documentation on 2026-12-14; no Azure resource was used. Run and capture during production.
# Follows: https://learn.microsoft.com/en-us/azure/ai-services/content-understanding/quickstart/use-rest-api (Python, Video tab)
#          https://learn.microsoft.com/en-us/azure/ai-services/content-understanding/video/overview
# Resources: the Foundry resource of analyze_image_cu.py; a short video reachable by URL (your own, without people;
#            the quickstart lists a public Microsoft sample video you can use instead).
# Cost class: medium: under 5 USD (video analysis is billed by video length plus model tokens; keep it under a minute).
# Clean-up: nothing is created. Delete the model deployments when you finish the course.
"""Segment a video with the prebuilt RAG analyzer and print one description per segment."""
import os

from azure.ai.contentunderstanding import ContentUnderstandingClient
from azure.ai.contentunderstanding.models import AnalysisInput
from azure.identity import DefaultAzureCredential

endpoint = os.environ["CONTENTUNDERSTANDING_ENDPOINT"]
video_url = os.environ["VIDEO_URL"]

client = ContentUnderstandingClient(endpoint=endpoint, credential=DefaultAzureCredential())
poller = client.begin_analyze(analyzer_id="prebuilt-videoSearch", inputs=[AnalysisInput(url=video_url)])
result = poller.result()                                   # analysis is a long-running operation

for warning in result.warnings or []:                      # guardrail detections arrive as warnings
    print("WARNING", warning.code, warning.message)

# prebuilt-videoSearch returns one content item per segment: iterate, do not read only contents[0]
for number, segment in enumerate(result.contents, start=1):
    summary = segment.fields.get("Summary")
    print(f"segment {number}: {segment.start_time_ms} ms to {segment.end_time_ms} ms")
    print("  ", summary.value if summary else "(no Summary field)")
