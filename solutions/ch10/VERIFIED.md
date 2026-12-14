# Chapter 10: what was verified

Run on 2026-12-14, macOS (Darwin), Python 3.15.2, pytest 9.2.0, from the repository root (`course_repo/`).

## Reference solution and offline helper
Command:
```
python -m pytest -q -p no:cacheprovider solutions/ch10
```
Last lines of the real output:
```
..........................                                               [100%]
26 passed in 0.03s
```
What the 26 tests assert: `check_generation_options` accepts the documented quickstart body and reports a wrong
fixed size, `n`, quality, compression, a transparent background without PNG, and `partial_images` without `stream`;
`check_flexible_size` applies the four documented limits for custom sizes; `png_info` reads width, height and the
alpha flag from an IHDR chunk; `extract_images` decodes `b64_json` items and raises `ContentFiltered` for the
documented `contentFilter` error body; `poll_video` stops at a terminal state and gives up after `max_polls`;
`check_edit_request` (the solution) reports every rule of the exercise in order.

## Lab step 6 (one test)
```
python -m pytest -q -p no:cacheprovider solutions/ch10 -k content_filter
.                                                                        [100%]
1 passed, 25 deselected in 0.01s
```

## Starter (expected to fail before the learner's change)
```
python -m pytest -q -p no:cacheprovider exercises/ch10
8 failed in 0.06s
```
Every failure is the `NotImplementedError` of the unfinished starter.

## Not verified here
- `labs/ch10/generate_image.py`, `edit_image_mask.py`, `generate_video.py` and `remix_video.py` call Microsoft
  Foundry. They were written from the documentation on 2026-12-14 and have NOT been run: no Azure resource was
  created and no image or video was generated. They only passed a syntax check (`python -m py_compile`).
- The tests use 33-byte PNG headers built in memory and hand-written response fixtures copied from the documented
  JSON shapes. No real service response was captured.
- The limits coded in `trailhead_ai/ch10_image_request.py` (sizes, 1 to 10 images, partial images 0 to 3) are the
  values on the Learn page updated 2026-11-24. They differ per model and can change.
