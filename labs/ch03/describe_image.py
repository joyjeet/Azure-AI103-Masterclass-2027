# NOT YET RUN: written from the documentation on 2026-12-14; no Azure resource was used. Run and capture during production.
#
# Chapter 3 lab: consume a multimodal model. The request sends text and one image in the same
# user message. Use a photo of your own (for example a tent or a backpack): the course
# repository contains no images. Exam objective D2.1 (consume multimodal models).
#
# Follows "Use the Azure OpenAI Responses API" (Image input, Base64-encoded image):
#   https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/responses
#
# Resources: the Foundry project from chapter 2 and a deployment of a vision-enabled model.
# Cost class: low: cents (one request with one image per run).
# Clean-up: nothing is created by this script. When you finish the chapter:
#   az group delete --name <your-lab-resource-group> --yes --no-wait
#
# Setup:  pip install "azure-ai-projects>=2.3.0"  and  az login
# Environment (see .env.example): FOUNDRY_PROJECT_ENDPOINT, MODEL_DEPLOYMENT_NAME
# Run:  python labs/ch03/describe_image.py path/to/photo.jpg
import base64
import os
import sys

from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential

if len(sys.argv) != 2 or not sys.argv[1].lower().endswith((".jpg", ".jpeg")):
    raise SystemExit("usage: python labs/ch03/describe_image.py path/to/photo.jpg")

with open(sys.argv[1], "rb") as image_file:
    base64_image = base64.b64encode(image_file.read()).decode("utf-8")

with (
    DefaultAzureCredential() as credential,
    AIProjectClient(endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"], credential=credential) as project_client,
    project_client.get_openai_client() as openai_client,
):
    response = openai_client.responses.create(
        model=os.environ["MODEL_DEPLOYMENT_NAME"],
        instructions="You inspect returned rental gear. Describe visible damage or dirt in two sentences.",
        input=[
            {
                "role": "user",
                "content": [
                    {"type": "input_text", "text": "What is the condition of this item?"},
                    {"type": "input_image", "image_url": f"data:image/jpeg;base64,{base64_image}"},
                ],
            }
        ],
    )
    print(f"Response output: {response.output_text}")
