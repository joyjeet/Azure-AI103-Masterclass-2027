# NOT YET RUN: written from the documentation on 2026-12-14; no Azure resource was used. Run and capture during production.
# Follows: https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/continuous-scheduled-evaluation
# Resources: a Microsoft Foundry project with an Application Insights resource connected, an agent that has
#            received some traffic (for example the chapter 8 agent), and one chat model deployment as the judge.
#            The project's managed identity needs the Foundry User role. Sign in with `az login`.
# Cost class: medium: the rule runs every hour until you delete it, and each run calls the judge model.
#             Application Insights bills for the stored telemetry.
# Clean-up: run the script again with --delete to remove the rule (project.evaluation_rules.delete(id=...)), or
#           turn the recurring evaluation off in the agent's Monitor settings (gear icon).
"""Create an hourly rule that evaluates up to 10 recent traces of one agent.

    python labs/ch09/05_scheduled_trace_evaluation.py            creates or updates the rule
    python labs/ch09/05_scheduled_trace_evaluation.py --delete   removes the rule (clean-up)
"""
import os
import sys
import time

from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import (
    EvaluationRule,
    EvaluationRuleEventType,
    HourlyRecurrenceSchedule,
    RecurrenceTrigger,
    ScheduleProvisioningStatus,
    TraceEvaluationRuleAction,
    TracesEvalRunDataSource,
)
from azure.identity import DefaultAzureCredential

AGENT_NAME = os.environ.get("AGENT_NAME", "trailhead-rental-assistant")
RULE_ID = "trailhead-hourly-trace-eval"
PENDING = (ScheduleProvisioningStatus.CREATING, ScheduleProvisioningStatus.UPDATING)
DELETE = "--delete" in sys.argv[1:]

with AIProjectClient(
    endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"],
    credential=DefaultAzureCredential(),
) as project:
    if DELETE:
        # Clean-up, as in the SDK sample sample_trace_evaluation_rule.py. Not run for the draft of this course.
        project.evaluation_rules.delete(id=RULE_ID)
        print(f"Rule {RULE_ID} deleted.")
        sys.exit(0)

    openai_client = project.get_openai_client()
    judge = os.environ["MODEL_DEPLOYMENT_NAME"]

    trace_eval = openai_client.evals.create(
        name="Trailhead scheduled trace evaluation",
        data_source_config={"type": "azure_ai_source", "scenario": "traces"},
        testing_criteria=[
            {
                "type": "azure_ai_evaluator",
                "name": "coherence",
                "evaluator_name": "builtin.coherence",
                "initialization_parameters": {"deployment_name": judge},
                "data_mapping": {"query": "{{item.query}}", "response": "{{item.response}}"},
            }
        ],
    )
    rule = project.evaluation_rules.create_or_update(
        id=RULE_ID,
        evaluation_rule=EvaluationRule(
            display_name="Trailhead hourly trace evaluation",
            description="Evaluates recent traces of the rental assistant every hour",
            action=TraceEvaluationRuleAction(
                eval_id=trace_eval.id,
                source=TracesEvalRunDataSource(agent_name=AGENT_NAME, max_traces=10),
            ),
            event_type=EvaluationRuleEventType.TIMER_TRIGGER,
            schedule=RecurrenceTrigger(interval=1, schedule=HourlyRecurrenceSchedule()),
            enabled=True,
        ),
    )
    # The schedule is provisioned in the background. Wait before you change or delete the rule.
    while rule.provisioning_status in PENDING:
        time.sleep(5)
        rule = project.evaluation_rules.get(id=rule.id)
    print(f"Rule {rule.id}: {rule.provisioning_status}")

    print(
        "The rule is active and calls the judge model every hour. When you are done, run this script again "
        "with --delete, or turn the recurring evaluation off in the agent's Monitor settings (gear icon)."
    )
