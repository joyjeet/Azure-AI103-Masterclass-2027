# Capstone: the Trailhead assistant

Build one assistant for the fictional company Trailhead Gear Rentals that combines the four things the AI-103 outline
keeps returning to: **grounding**, **an agent with tools and an approval gate**, **evaluation**, and **one modality**.
The capstone is independent practice material. It is not an official exam task, and completing it does not predict an
exam result.

You can do the design work and the acceptance checks offline. Running the assistant against Microsoft Foundry needs an
Azure subscription and costs money; delete the resources when you finish.

## What you build
| Part | Requirement | Chapters to reuse |
|---|---|---|
| 1. Grounding | The assistant answers policy and catalogue questions only from `data/docs/*.md` and `data/catalog.json`. Every answer cites the source file and quotes the sentence it relies on. A question outside the sources is refused, not guessed. | 6 |
| 2. Agent with tools | At least two read tools (for example `search_policies`, `get_catalog_item`) and at least one write tool from this list: `apply_fee`, `create_booking`, `issue_refund`. | 8, 9 |
| 3. Approval gate | A write tool never runs before a person has approved that specific call. A rejected call is not executed, and the agent tells the user so. Every decision is logged with who decided. | 5, 9 |
| 4. Evaluation | A test set of at least five questions with expected answers. Measure groundedness and relevance, set your own thresholds before you run, and write an error analysis of the weakest row. | 7 |
| 5. One modality | Add exactly one of: **vision** (a photo of returned gear), **text** (structured extraction from a customer note, chapter 12), **speech** (a spoken question or a spoken reply, chapter 13) or **document** (a damage report form analysed with Content Understanding, chapter 14). Its output must feed an answer or a tool call. | 10 to 14 |

## Evidence to hand in
Create `capstone/submission/` with these four files. `capstone/sample_submission/` shows the format; its content was
written by the course author and is not the output of a model or of an evaluation run.

| File | Content |
|---|---|
| `answers.jsonl` | One JSON object per line: `id`, `question`, `answer`, `citations` (a list of `{"source", "quote"}`; `source` is a file name under `data/docs` or `catalog.json`; `quote` is copied from that file). At least five answers. At least one out-of-scope question with `"refused": true` and an empty `citations` list. |
| `tool_log.jsonl` | One object per tool call: `step`, `tool`, `arguments`, `approval` (`null` for read tools; `{"decision": "approved" or "rejected", "by": "<role>"}` for write tools), `executed` (true or false). It must contain an executed read call, an approved and executed write call, and a rejected write call that was not executed. |
| `evaluation.json` | `dataset_size` (5 or more), `metrics` with `groundedness` and `relevance`, each `{"score", "threshold"}`, and `error_analysis`, a list of `{"row", "finding", "action"}`. |
| `modality.json` | `modality` (`vision`, `text`, `speech` or `document`), `input_file` (a path inside the submission folder), `output` (what the modality step produced), `used_by` (`answer` or `tool`). |

Do not put keys, subscription ids, tenant names or real personal data in these files. Use roles such as "shop staff"
in the `by` field, not names of real people.

## Check your work
From the repository root:

```
python capstone/acceptance_checks.py capstone/submission
python -m pytest -q -p no:cacheprovider capstone
```

The first command prints one PASS or FAIL line per part and the reasons for a failure. The second runs the tests of
the checker itself. The checks are offline. They verify what a file can prove: that each quote really occurs in the
cited source, that no write tool ran without an approval, that your scores meet the thresholds you set, and that the
modality input exists. They cannot prove that an answer came from a model or that your Azure resources are configured
safely. `RUBRIC.md` covers those points by review.

## Suggested order
1. Write the five test questions, the expected answers and one out-of-scope question first.
2. Build grounding and make the citations work before you add any tool.
3. Add the read tools, then one write tool behind the approval gate. Test the rejection path on purpose.
4. Run the evaluation, read the weakest row, change one thing, and run it again.
5. Add the modality last, and connect its output to an answer or a tool call.
6. Run the acceptance checks, score yourself with the rubric, and delete the Azure resources.

## Safety and cost
- Keyless authentication only (`DefaultAzureCredential`). No keys in code or in the submission.
- The write tools act on a local JSON file or an in-memory store. Do not connect them to a real payment or booking system.
- Set a budget alert before you deploy a model, and delete the resource group when you are done.
