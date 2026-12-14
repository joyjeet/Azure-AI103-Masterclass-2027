# AI-103 Full Course 2027 — Azure AI Apps & Agents Developer Certification: course repository

Hands-on material for a free, independent preparation course for exam AI-103 (Developing AI Apps and Agents on Azure).
Not affiliated with, endorsed by or sponsored by Microsoft.

**Status (2026-12-14):** the offline code, exercises, solutions and tests run without Azure and pass. The Azure labs
under `labs/` are written from the Microsoft documentation and **have not been run yet**: each file header says so
until its lab has run during recording, and then names the run.

## Episode checkpoints
Each module has two annotated tags. `epNN-start` adds that module's starter exercises, its labs and the helper module
it walks through; `epNN-end` adds the solutions, the debugging fixes and (for modules 4, 5, 6, 12 and 13) the C# port.
`git checkout ep03-start` gives you exactly what the module starts from; `git diff ep03-start ep03-end` shows what it
builds. Module 14 also adds the capstone.

## The sample company: Trailhead Gear Rentals (fictional)
The same fictional outdoor-gear rental company as the GitHub Copilot (GH-300) course. Here it gets an AI assistant:
a grounded chat app, a retrieval index over its policies, agents with tools, and vision, text, speech and document
features. All names, products, prices and policies are invented.

| Path | What it is |
|---|---|
| `data/catalog.json` | 12 rental products |
| `data/docs/*.md` | Rental policy, damage and cleaning, safety guides, FAQ (the grounding corpus) |
| `src/python/trailhead_ai/` | Helper modules. **Offline** modules have tests that run without Azure. |
| `labs/chNN/` | Scripts that call Microsoft Foundry. **Written from the documentation and not yet run** (see each file header). |
| `exercises/chNN/`, `solutions/chNN/` | One exercise per chapter with a checked solution |
| `capstone/` | The Trailhead assistant capstone brief, acceptance checks and rubric |

## Two kinds of code
1. **Offline code** (chunking, score fusion, tool-schema checks, cost arithmetic, evaluation metrics, parsers). It needs
   only Python and pytest: `python -m pip install -r requirements-offline.txt && python -m pytest -q solutions capstone`
   (the `exercises/` starters fail on purpose until you solve them).
2. **Azure labs** under `labs/`. They need an Azure subscription and a Microsoft Foundry project, and they cost money
   to run. Each lab lists its resources, an estimated cost class and a clean-up step. Sign in with `az login`; the
   labs use keyless authentication (`DefaultAzureCredential`). Never commit keys.

Labs that import `trailhead_ai` need `PYTHONPATH=src/python` (chapter 3 also `solutions/ch03`). The capstone brief,
rubric and offline acceptance checks are in `capstone/`. Lab packages (install only what a lab needs; versions are
in each lab's `SOURCES.md`): `openai`, `azure-identity`, `azure-ai-projects`, `azure-search-documents`,
`azure-ai-contentsafety`, `azure-ai-contentunderstanding`, `azure-cognitiveservices-speech`, `opentelemetry-sdk`,
`azure-monitor-opentelemetry`, `requests`.

## Code reading, debugging and C#
- `exercises/chNN/CODE_READING.md`: real snippets from this repository, each with a question, the answer and the
  command that checks it.
- `exercises/chNN/DEBUGGING.md`: one broken variant of real course code per chapter (`exercises/chNN/debug/`). Fix it
  until `python -m pytest -q exercises/chNN/debug` passes. The reference fixes are in `solutions/chNN/debug/`.
- `dotnet/`: C# (.NET 10) ports of offline course logic (retry and backoff, MCP approval gate, reciprocal rank fusion,
  strict-schema checker, word error rate), with xUnit tests that mirror the Python cases. Run `dotnet test dotnet/TrailheadAi.slnx`.

## Licence
Code: MIT (`LICENSE`). Course text: CC BY 4.0 (`LICENSE-CONTENT.md`). Third-party material and trademarks:
`THIRD_PARTY_NOTICES.md`. Independent course, not affiliated with, endorsed by or sponsored by Microsoft; the
practice questions are original, not exam questions.

