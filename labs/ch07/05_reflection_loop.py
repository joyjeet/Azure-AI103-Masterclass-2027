# NOT YET RUN: written from the documentation on 2026-12-14; no Azure resource was used. Run and capture during production.
# Follows: https://learn.microsoft.com/en-us/azure/architecture/ai-ml/guide/ai-agent-design-patterns
#          (maker-checker loops, also called reflection loops: acceptance criteria, iteration cap, fallback)
#          https://learn.microsoft.com/en-us/azure/foundry/quickstarts/get-started-code (responses.create)
# Needs: a Microsoft Foundry project with one chat model deployment; `az login`; a role that allows inference.
# Packages: azure-ai-projects, azure-identity, openai
# Cost class: low: cents (at most three drafts and three critiques)
# Clean-up: nothing is created.
"""A self-critique loop: a maker call drafts, a checker (a rule plus a critic call) reviews, with a cap of three."""
import os
import sys
from pathlib import Path

from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src" / "python"))
sys.path.insert(0, str(ROOT / "solutions" / "ch07"))
from ch07_reflection_solution import reflection_loop  # noqa: E402  (exercise solution, tested locally)
from trailhead_ai.ch07_evaluation import unsupported_numbers  # noqa: E402

project = AIProjectClient(endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"], credential=DefaultAzureCredential())
openai = project.get_openai_client()
model = os.environ["MODEL_DEPLOYMENT_NAME"]

CONTEXT = (
    "Late returns: Gear returned after 10:00 on the return day is late. The late fee is 150 percent of the "
    "daily rate for each started late day, capped at the replacement value of the item."
)
QUESTION = "I returned a tent with a daily rate of 18 euros two days late. What do I owe?"


def maker(feedback: str | None) -> str:
    prompt = f"Answer only from the sources. Show the calculation.\nSources: {CONTEXT}\nQuery: {QUESTION}"
    if feedback:
        prompt += f"\nA reviewer found these problems in your last answer. Fix them: {feedback}"
    return openai.responses.create(model=model, input=prompt).output_text


def checker(draft: str) -> list[str]:
    # Rule first: cheap and deterministic. 54 is 18 x 1.5 x 2, so it is allowed as a derived number.
    allowed = CONTEXT + " " + QUESTION + " 1.5 27 54 2"
    problems = [f"number {n} is not supported by the sources" for n in unsupported_numbers(draft, allowed)]
    # Then a critic call with explicit acceptance criteria and a fixed output format.
    verdict = openai.responses.create(
        model=model,
        input=(
            "You are a strict reviewer. Acceptance criteria: every statement is supported by the sources, "
            "and the question is answered. Reply with exactly PASS, or FAIL: followed by one sentence.\n"
            f"Sources: {CONTEXT}\nQuery: {QUESTION}\nAnswer to review: {draft}"
        ),
    ).output_text.strip()
    if not verdict.upper().startswith("PASS"):
        problems.append(verdict)
    return problems


result = reflection_loop(maker, checker, max_iterations=3)
print("approved:", result["approved"], "| drafts:", result["iterations"], "| escalate to a person:", result["escalate"])
for number, problems in enumerate(result["history"], start=1):
    print(f"draft {number} problems: {problems}")
print(f"Final answer: {result['answer']}")
