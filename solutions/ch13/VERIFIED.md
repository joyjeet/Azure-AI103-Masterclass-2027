# Chapter 13: what was run

Run on 2026-12-14, macOS, Python 3.15.2, pytest 9.2.0, from `Azure_AI103_Certification_2027/course_repo`.
The interpreter named in the authoring brief (`JoyTechVideoPersonalBranding/.venv/bin/python`) has no pytest
installed, so the commands were run with the sprint's scratchpad virtual environment (Python 3.15.2, pytest 9.2.0).
`<python>` below stands for that interpreter.

## Solution and helper tests
Command: `<python> -m pytest -q -p no:cacheprovider solutions/ch13`
```
.................                                                        [100%]
17 passed in 0.05s
```
Command: `<python> -m pytest -q -p no:cacheprovider solutions/ch13/test_ch13_wer.py`
```
8 passed in 0.01s
```

## Starter (fails by design until the learner completes it)
Command: `<python> -m pytest -q -p no:cacheprovider exercises/ch13`
```
8 failed in 0.07s
```

## Word error rate of the sample utterances (percent: base result, custom result)
Computed with `solutions/ch13/wer.py` on `exercises/ch13/transcripts.json`:
```
33.3 0.0
12.5 0.0
0.0 11.1
```
The "base" and "custom" lines in that file are invented examples written for the course. They are not output of a
speech service, and the numbers say nothing about any real model.

## Not run
`labs/ch13/01_text_to_speech_ssml.py`, `02_speech_to_text_file.py`, `03_voice_live_session.py`,
`04_audio_reasoning.py` and `05_speech_translation.py` need Azure resources. They were written from the documentation
and only compiled (`python -m py_compile`). No Azure resource was created, no audio was synthesized or recognized, and
no output is recorded for them. `labs/ch13/out/` does not exist until lab step 2 is run.
