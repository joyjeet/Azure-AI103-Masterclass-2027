# NOT YET RUN: written from the documentation on 2026-12-14; no Azure resource was used. Run and capture during production.
# Follows: https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/trace-agent-client-side
#          (export traces to Azure Monitor: project.telemetry connection string + configure_azure_monitor)
#          https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/trace-agent-setup (connect Application Insights)
# Needs: a Microsoft Foundry project with an Application Insights resource connected and one chat model deployment;
#        `az login`; Contributor or higher on the project; Log Analytics Reader on the Application Insights
#        resource to view the traces.
# Packages: azure-ai-projects, azure-identity, openai, opentelemetry-sdk, azure-core-tracing-opentelemetry,
#           azure-monitor-opentelemetry
# Cost class: low: cents (one short model call; Application Insights bills by data volume and retention)
# Clean-up: nothing is created by the script. Telemetry follows the retention of the Application Insights resource.
"""Send the same kind of trace to Application Insights so it appears in the Foundry portal and in Azure Monitor."""
import os

os.environ["AZURE_EXPERIMENTAL_ENABLE_GENAI_TRACING"] = "true"
# Content recording stays off: message contents can include sensitive user data.
# os.environ["OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT"] = "true"   # development only

from azure.ai.projects import AIProjectClient  # noqa: E402
from azure.identity import DefaultAzureCredential  # noqa: E402
from azure.monitor.opentelemetry import configure_azure_monitor  # noqa: E402
from opentelemetry import trace  # noqa: E402

with (
    DefaultAzureCredential() as credential,
    AIProjectClient(endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"], credential=credential) as project,
):
    # Get the Application Insights connection string from the project
    connection_string = project.telemetry.get_application_insights_connection_string()
    configure_azure_monitor(connection_string=connection_string)

    tracer = trace.get_tracer(__name__)
    with tracer.start_as_current_span("trailhead-answer-question"):
        openai = project.get_openai_client()
        response = openai.responses.create(
            model=os.environ["MODEL_DEPLOYMENT_NAME"],
            input="In one sentence: why must a rented tent be returned dry?",
        )
        print(f"Response output: {response.output_text}")
