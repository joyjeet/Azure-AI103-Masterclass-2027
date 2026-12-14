# Chapter 13 exercise: measure recognition with word error rate

Before you customize speech recognition you need a number that tells you whether the change helped. The documentation
names word error rate (WER) as the standard measure. In this exercise you implement it. No Azure resource is needed.

## Definition (from the documentation, read 2026-12-14)
`WER = (I + D + S) / N`
- `N`: number of words in the human-labelled reference transcript
- `I`: insertions, words wrongly added in the recognition result (the hypothesis)
- `D`: deletions, words of the reference that are missing in the hypothesis
- `S`: substitutions, words replaced by another word

The Foundry portal and Speech Studio show the quotient multiplied by 100. The REST API and the Speech CLI do not.

Source: https://learn.microsoft.com/en-us/azure/ai-services/speech-service/how-to-custom-speech-evaluate-data

## Task
1. Complete `word_error_rate` and `better_model` in `starter_wer.py`. The docstrings give the exact return values.
2. Run the tests from the repository root: `python -m pytest -q -p no:cacheprovider exercises/ch13`.
   They report `8 failed` before you start and `8 passed` when both functions are complete.
3. Use your function on `transcripts.json`. The file holds three fictional utterances. The "base" and "custom" lines
   are invented examples of recognition errors written for this course; they are not output of a speech service.
4. For each utterance, write down which result is better and which kind of error decides it.
5. Optional, with Azure: transcribe the file from lab step 2 with and without the phrase list and compare the two
   rates with your function.

## Check your work
`python -m pytest -q -p no:cacheprovider solutions/ch13` runs the reference solution and the helper tests.
