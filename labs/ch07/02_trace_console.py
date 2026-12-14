# NOT YET RUN: written from the documentation on 2026-12-14; no Azure resource was used. Run and capture during production.
# Follows: https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/trace-agent-client-side
#          (enable GenAI tracing, export traces to the console, trace custom functions)
# Needs: a Microsoft Foundry project with one chat model deployment; `az login`; a role that allows inference.
#        No Application Insights resource is needed for console export.
# Packages: azure-ai-projects, azure-identity, openai, opentelemetry-sdk, azure-core-tracing-opentelemetry
# Cost class: low: cents (one short model call)
# Clean-up: nothing is created.
"""Print OpenTelemetry spans for one grounded answer to the terminal: a parent span and two child steps."""
import os

os.environ["AZURE_EXPERIMENTAL_ENABLE_GENAI_TRACING"] = "true"  # GenAI tracing is opt-in; set before instrument()

from azure.ai.projects import AIProjectClient  # noqa: E402
from azure.ai.projects.telemetry import AIProjectInstrumentor, trace_function  # noqa: E402
from azure.identity import DefaultAzureCredential  # noqa: E402
from opentelemetry import trace  # noqa: E402
from opentelemetry.sdk.trace import TracerProvider  # noqa: E402
from opentelemetry.sdk.trace.export import ConsoleSpanExporter, SimpleSpanProcessor  # noqa: E402

# Set up console tracing
tracer_provider = TracerProvider()
tracer_provider.add_span_processor(SimpleSpanProcessor(ConsoleSpanExporter()))
trace.set_tracer_provider(tracer_provider)

# Enable instrumentation
AIProjectInstrumentor().instrument()
tracer = trace.get_tracer(__name__)

CONTEXT = "Tents must be returned dry. A wet tent incurs a drying fee of 12 euros."


@trace_function("retrieve-context")
def retrieve(question: str) -> str:
    """Stand-in for the search call of chapter 6. Parameters and the return value are recorded on the span."""
    return CONTEXT


with (
    DefaultAzureCredential() as credential,
    AIProjectClient(endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"], credential=credential) as project,
):
    openai = project.get_openai_client()
    question = "What does a wet tent cost me?"
    with tracer.start_as_current_span("answer-question") as span:
        span.set_attribute("trailhead.question_length", len(question))
        context = retrieve(question)
        with tracer.start_as_current_span("generate"):
            response = openai.responses.create(
                model=os.environ["MODEL_DEPLOYMENT_NAME"],
                input=f"Answer only from the sources.\nSources: {context}\nQuery: {question}",
            )
        span.set_attribute("trailhead.output_tokens", response.usage.output_tokens)
    print(f"Response output: {response.output_text}")
