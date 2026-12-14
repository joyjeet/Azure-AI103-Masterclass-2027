# Capstone rubric: the Trailhead assistant

Score yourself, or ask a study partner to review your work. 100 points. The acceptance checks cover the lines marked
"checked offline"; everything else is judged by reading your code, your logs and your notes. The point split follows
the weight of the exam domains only loosely; it is a study aid, not an official scoring scheme.

| # | Criterion | Points | Evidence |
|---|---|---|---|
| 1 | **Grounded answers.** Each answer uses only the course sources and quotes the sentence it relies on. | 15 | `answers.jsonl`: quotes found in the cited file (checked offline) |
| 2 | **Refusal.** An out-of-scope question is refused clearly, without invented facts. | 5 | `answers.jsonl`: one row with `refused: true` (checked offline); the wording of the refusal (review) |
| 3 | **Retrieval design.** You can explain the chunking, the search mode and why they fit these documents. | 10 | A short design note in your submission (review) |
| 4 | **Tool definitions.** Each tool has a clear description and a strict parameter schema; read and write tools are separated. | 10 | Your tool definitions (review) |
| 5 | **Approval gate.** No write tool runs without an approval of that call; rejection is handled and reported to the user. | 15 | `tool_log.jsonl` (checked offline); the code path for rejection (review) |
| 6 | **Audit trail.** Every tool call and decision is logged with step, arguments, decision and the role that decided. | 5 | `tool_log.jsonl` (checked offline for presence; completeness by review) |
| 7 | **Evaluation.** Groundedness and relevance are measured on five or more rows, with thresholds set before the run. | 10 | `evaluation.json` (checked offline) |
| 8 | **Error analysis.** The weakest row is explained, one change is made, and the effect is measured again. | 10 | `evaluation.json` `error_analysis` (form checked offline; quality by review) |
| 9 | **Modality.** One modality works end to end and its output changes an answer or a tool call. | 10 | `modality.json` and its input file (checked offline); a recorded run (review) |
| 10 | **Security and cost.** Keyless authentication, no secrets in the repository or the submission, resources deleted afterwards. | 10 | Code and repository history (review); your clean-up note (review) |

## Reading your score
- 85 to 100: every part works and you can explain each design decision. Use the mock exams to find remaining gaps.
- 65 to 84: the assistant works, but one part is thin. Revisit the chapter listed for that part in `README.md`.
- Below 65: rebuild the weakest part before you move on. The capstone is practice; repeating a part is the point.

## Common reasons for losing points
- A quote was typed from memory and differs from the source by a word. Copy it.
- The approval is asked once at the start of the conversation instead of for each write call.
- The thresholds were chosen after looking at the scores.
- The modality step runs, but nothing uses its output.
- A key or a subscription id appears in a log file.
