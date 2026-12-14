# Chapter 11: what was verified

Run on 2026-12-14, macOS (Darwin), Python 3.15.2, pytest 9.2.0, from the repository root (`course_repo/`).

## Reference solution and offline helper
Command:
```
python -m pytest -q -p no:cacheprovider solutions/ch11
```
Last lines of the real output:
```
.....................                                                    [100%]
21 passed in 0.02s
```
What the 21 tests assert: `image_message` builds one text part and one `image_url` part per image and enforces the
detail values and the image count; `check_alt_text` reports a referring phrase, more than two sentences, repeated
surrounding text and empty text; `video_segments` returns every `audioVisual` content item of a result;
`box_corners` adds width and height to the corner; `flagged_categories`, `shield_request` and `attacked_documents`
read and build the documented moderation and Prompt Shields shapes; `gate_image` (the solution) allows, reviews,
rejects and fails closed by the five rules of the exercise.

## Lab step 5 (one test)
```
python -m pytest -q -p no:cacheprovider solutions/ch11 -k box_corners
1 passed, 20 deselected in 0.02s
```

## Starter (expected to fail before the learner's change)
```
python -m pytest -q -p no:cacheprovider exercises/ch11
7 failed in 0.09s
```
Every failure is the `NotImplementedError` of the unfinished starter.

## Not verified here
- `labs/ch11/describe_image.py`, `analyze_image_cu.py`, `analyze_video_cu.py` and `screen_image.py` call Microsoft
  Foundry, Content Understanding and Content Safety. They were written from the documentation on 2026-12-14 and
  have NOT been run: no Azure resource was created and no image or video was analyzed. They only passed a syntax
  check (`python -m py_compile`).
- Not confirmed by a run: the attribute names of the SDK result objects beyond those shown in the official samples
  (`result.warnings`, the value of `item.category` in the Content Safety response), keyless access to the Prompt
  Shields REST endpoint with the `https://cognitiveservices.azure.com/.default` scope, and the Markdown that
  `prebuilt-read` returns for a photo.
- All test fixtures were written by hand from the documented JSON shapes. No real service response was captured.
- The alt text checks are three rules taken from Microsoft Support and W3C guidance. Passing them does not make an
  alt text accurate; a person still has to compare it with the image.
