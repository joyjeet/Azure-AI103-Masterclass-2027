# Chapter 1: what was verified

Run on 2026-12-14 (UTC), macOS (Darwin x86_64), Python 3.15.2, pytest 9.2.0. Standard library and pytest only.

## The solution and the table (from the repository root)
Command:
```
python -m pytest -q -p no:cacheprovider solutions/ch01
```
Last lines of the real output:
```
.......................                                                  [100%]
23 passed in 0.04s
```
What the 23 checks assert: the table has 15 rows with unique ids, non-empty signals, a boundary sentence and a
learn.microsoft.com source each; `validate_needs` rejects an empty set and names unknown needs in sorted order;
`choose` returns the documented best match for 13 single-service scenarios, ranks the prompt agent before the hosted
agent when no custom code is needed and the other way round when custom code is needed, keeps table order for equal
scores, drops rows with score 0, honours `top`, and works with a custom table; `explain` prints the exact line format.

## The starter (from the repository root)
```
python -m pytest -q -p no:cacheprovider exercises/ch01
...
21 failed, 2 passed in 0.15s
```
This is intended: the two starter functions raise `NotImplementedError` until the learner completes them. The two
checks that pass test the table and `validate_needs`, which the learner does not write.

## Started from the wrong folder (the first troubleshooting entry of the chapter)
```
cd solutions/ch01 && python -m pytest -q -p no:cacheprovider
...
!!!!!!!!!!!!!!!!!!!! Interrupted: 1 error during collection !!!!!!!!!!!!!!!!!!!!
1 error in 0.13s
```

## The command-line form of the solution (from the repository root)
```
PYTHONPATH=src/python python solutions/ch01/ch01_chooser_solution.py ground_on_org_content citations few_uploaded_files
1. Foundry IQ knowledge base (Azure AI Search, agentic retrieval) | matched: citations, ground_on_org_content | boundary: If you only need a few uploaded files, file search is lighter weight.
2. File search tool | matched: few_uploaded_files | boundary: To ground on curated organizational content, use a Foundry IQ knowledge base.
```
```
PYTHONPATH=src/python python solutions/ch01/ch01_chooser_solution.py remember_user across_sessions
1. Memory (preview, Foundry Agent Service) | matched: across_sessions, remember_user | boundary: If each request stands alone, skip it.
```
```
PYTHONPATH=src/python python solutions/ch01/ch01_chooser_solution.py agent custom_code
1. Hosted agent (Foundry Agent Service) | matched: agent, custom_code | boundary: If instructions and tools are enough, prompt agents are simpler.
2. Prompt agent (Foundry Agent Service) | matched: agent | boundary: If you need custom code or a container, use hosted agents instead.
```
Exit status 0 each time. On Windows PowerShell set the variable first: `$env:PYTHONPATH = "src/python"` (not run on Windows).

## Not verified here
- `labs/ch01/compare_models.py` calls Microsoft Foundry. It was written from the official quickstart and was NOT run:
  no Azure resource was created for this draft. It has no recorded output. Run and capture it during production.
- The portal step (model catalog filters, model card tabs) needs the product and was not performed for this draft.
- The table in `src/python/trailhead_ai/ch01_service_chooser.py` is the course author's summary of the linked
  documentation pages (see `labs/ch01/SOURCES.md`). It is a study aid, not an official Microsoft decision tree.
