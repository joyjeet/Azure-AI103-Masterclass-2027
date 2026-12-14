# NOT YET RUN: written from the documentation on 2026-12-14; no Azure resource was used. Run and capture during production.
# Follows: https://learn.microsoft.com/en-us/azure/foundry/how-to/develop/cloud-evaluation (client setup)
#          https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation-datasets (evals.create, runs.create, inline data)
#          https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation-results (polling, output items, report URL)
#          https://learn.microsoft.com/en-us/azure/foundry/concepts/evaluation-evaluators/rag-evaluators (groundedness, relevance mappings)
# Needs: a Microsoft Foundry project with one chat model deployment (the judge model for AI-assisted evaluators);
#        `az login`; the Foundry User role on the project. Some evaluators have regional restrictions.
# Note: the evaluator reference pages name the judge parameter "deployment_name"; the dataset how-to shows "model".
#       This script follows the evaluator reference pages. If the service rejects the parameter, use "model".
# Packages: azure-ai-projects, azure-identity, openai
# Cost class: low: cents (four rows, five evaluators; judge calls count against the deployment's quota)
# Clean-up: the evaluation and its run stay in the project's Evaluations page; delete them there if not needed.
"""Score four precomputed Trailhead answers for groundedness, relevance, coherence, violence and F1."""
import json
import os
import time
from pathlib import Path
from pprint import pprint

from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import TestingCriterionAzureAIEvaluator
from azure.identity import DefaultAzureCredential
from openai.types.eval_create_params import DataSourceConfigCustom
from openai.types.evals.create_eval_jsonl_run_data_source_param import (
    CreateEvalJSONLRunDataSourceParam,
    SourceFileContent,
    SourceFileContentContent,
)

model_deployment = os.environ["MODEL_DEPLOYMENT_NAME"]
rows = [json.loads(line) for line in (Path(__file__).parent / "eval_data.jsonl").read_text().splitlines()]

project_client = AIProjectClient(
    endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"],
    credential=DefaultAzureCredential(),
)
openai_client = project_client.get_openai_client()

data_source_config = DataSourceConfigCustom(
    type="custom",
    item_schema={
        "type": "object",
        "properties": {
            "query": {"type": "string"},
            "context": {"type": "string"},
            "response": {"type": "string"},
            "ground_truth": {"type": "string"},
        },
        "required": ["query", "context", "response", "ground_truth"],
    },
)

testing_criteria = [
    TestingCriterionAzureAIEvaluator(
        type="azure_ai_evaluator",
        name="groundedness",
        evaluator_name="builtin.groundedness",
        initialization_parameters={"deployment_name": model_deployment},
        data_mapping={
            "query": "{{item.query}}",
            "context": "{{item.context}}",
            "response": "{{item.response}}",
        },
    ),
    TestingCriterionAzureAIEvaluator(
        type="azure_ai_evaluator",
        name="relevance",
        evaluator_name="builtin.relevance",
        initialization_parameters={"deployment_name": model_deployment},
        data_mapping={"query": "{{item.query}}", "response": "{{item.response}}"},
    ),
    TestingCriterionAzureAIEvaluator(
        type="azure_ai_evaluator",
        name="coherence",
        evaluator_name="builtin.coherence",
        initialization_parameters={"deployment_name": model_deployment},
        data_mapping={"query": "{{item.query}}", "response": "{{item.response}}"},
    ),
    TestingCriterionAzureAIEvaluator(
        type="azure_ai_evaluator",
        name="violence",
        evaluator_name="builtin.violence",
        data_mapping={"query": "{{item.query}}", "response": "{{item.response}}"},
    ),
    TestingCriterionAzureAIEvaluator(
        type="azure_ai_evaluator",
        name="f1_score",
        evaluator_name="builtin.f1_score",
        data_mapping={"ground_truth": "{{item.ground_truth}}", "response": "{{item.response}}"},
    ),
]

eval_object = openai_client.evals.create(
    name="trailhead-rag-quality",
    data_source_config=data_source_config,
    testing_criteria=testing_criteria,
)

eval_run = openai_client.evals.runs.create(
    eval_id=eval_object.id,
    name="trailhead-four-answers",
    data_source=CreateEvalJSONLRunDataSourceParam(
        type="jsonl",
        source=SourceFileContent(
            type="file_content",
            content=[SourceFileContentContent(item=row) for row in rows],
        ),
    ),
)

# Evaluation runs are asynchronous: poll until the run ends.
while True:
    run = openai_client.evals.runs.retrieve(run_id=eval_run.id, eval_id=eval_object.id)
    if run.status in ("completed", "failed", "canceled"):
        break
    time.sleep(5)
    print("Waiting for eval run to complete...")

if run.status != "completed":
    raise RuntimeError(f"Evaluation run ended in {run.status}: {run.error}")

output_items = list(openai_client.evals.runs.output_items.list(run_id=run.id, eval_id=eval_object.id))
pprint(output_items)
print(f"Report URL: {run.report_url}")
