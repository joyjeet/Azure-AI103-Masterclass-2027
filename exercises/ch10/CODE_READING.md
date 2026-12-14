# Chapter 10: code-reading exercises

Read the code, answer the question on paper, then open the answer. Every snippet is copied exactly from the file and line range named above it. Every answer was checked by running the command shown under it; the output is the real output of that run. Run on 2026-12-14, macOS (Darwin x86_64), Python 3.15.2, pytest 9.2.0, from the repository root. No Azure call is made.

Commands use the macOS/Linux shell form. On Windows PowerShell set the path first, for example `$env:PYTHONPATH = "src/python;solutions/ch04"`, then run `python` and paste the lines (not run on Windows).

## 1. Two problems from one option

`src/python/trailhead_ai/ch10_image_request.py`, lines 48-75:

```python
def check_generation_options(options: dict, flexible_size: bool = False) -> list[str]:
    """Return the problems in an image generation request body (an empty list means it passes)."""
    problems = []
    if not str(options.get("prompt", "")).strip():
        problems.append("prompt is required")
    size = options.get("size", "auto")
    if size != "auto":
        if flexible_size:
            problems += check_flexible_size(size)
        elif size not in FIXED_SIZES:
            problems.append(f"size must be one of {', '.join(FIXED_SIZES)}")
    if not 1 <= options.get("n", 1) <= 10:
        problems.append("n must be between 1 and 10")
    if options.get("quality", "high") not in QUALITIES:
        problems.append(f"quality must be one of {', '.join(QUALITIES)}")
    output_format = str(options.get("output_format", "png")).lower()
    if output_format not in OUTPUT_FORMATS:
        problems.append("output_format must be png or jpeg")
    if not 0 <= options.get("output_compression", 100) <= 100:
        problems.append("output_compression must be between 0 and 100")
    if options.get("background") == "transparent" and output_format != "png":
        problems.append("a transparent background requires output_format png")
    if "partial_images" in options:
        if not options.get("stream"):
            problems.append("partial_images needs stream set to true")
        if not 0 <= options["partial_images"] <= 3:
            problems.append("partial_images must be between 0 and 3")
    return problems
```

**Question.** What does `check_generation_options({"prompt": "tent", "partial_images": 4})` return?

<details><summary>Answer</summary>

**Answer.** `['partial_images needs stream set to true', 'partial_images must be between 0 and 3']`.

**Why.** Lines 70-74 check `partial_images` twice and do not stop after the first problem, so one bad option can produce two messages. The function collects every problem instead of raising on the first, so the caller can fix the whole request at once.

**Check it** (from the repository root):

```bash
PYTHONPATH=src/python python - <<'EOF'
from trailhead_ai.ch10_image_request import check_generation_options
print(check_generation_options({"prompt": "tent", "partial_images": 4}))
EOF
```

Output:

```text
['partial_images needs stream set to true', 'partial_images must be between 0 and 3']
```

</details>

## 2. Reading the PNG header

`src/python/trailhead_ai/ch10_image_request.py`, lines 78-83:

```python
def png_info(data: bytes) -> tuple[int, int, bool]:
    """Read width, height and "has an alpha channel" from the IHDR chunk of a PNG file."""
    if data[:8] != PNG_SIGNATURE or data[12:16] != b"IHDR" or len(data) < 26:
        raise ValueError("not a PNG file")
    width, height, _bit_depth, colour_type = struct.unpack(">IIBB", data[16:26])
    return width, height, colour_type in (4, 6)
```

**Question.** `png_header(w, h, colour_type)` (the helper used in `solutions/ch10/test_ch10_image_request.py`) writes a PNG signature and an IHDR chunk. What does `png_info` return for colour type 2 and for colour type 6, and which colour types count as having an alpha channel?

<details><summary>Answer</summary>

**Answer.** `(512, 768, False)` for colour type 2 and `(512, 768, True)` for colour type 6. Colour types 4 and 6 have an alpha channel.

**Why.** Line 82 unpacks width, height, bit depth and colour type from bytes 16-26 as big-endian values. Line 83 returns `colour_type in (4, 6)`: 4 is grayscale with alpha and 6 is RGB with alpha; type 2 is RGB without alpha. A mask without an alpha channel is reported by the chapter 10 exercise.

**Check it** (from the repository root):

```bash
PYTHONPATH=src/python python - <<'EOF'
import struct


def png_header(width, height, colour_type=6):
    ihdr = struct.pack(">IIBBBBB", width, height, 8, colour_type, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + struct.pack(">I", 13) + b"IHDR" + ihdr + b"\x00\x00\x00\x00"

from trailhead_ai.ch10_image_request import png_info
print(png_info(png_header(512, 768, colour_type=2)))
print(png_info(png_header(512, 768, colour_type=6)))
EOF
```

Output:

```text
(512, 768, False)
(512, 768, True)
```

</details>

## 3. A video job that never finishes

`src/python/trailhead_ai/ch10_image_request.py`, lines 96-105:

```python
def poll_video(retrieve, video: dict, sleep, interval: float = 20, max_polls: int = 30) -> dict:
    """Ask for the job status until it is terminal. `retrieve(video_id)` and `sleep(seconds)` are injected."""
    polls = 0
    while video["status"] not in VIDEO_TERMINAL_STATES:
        if polls >= max_polls:
            raise TimeoutError(f"video {video['id']} is still {video['status']} after {polls} polls")
        sleep(interval)
        video = retrieve(video["id"])
        polls += 1
    return video
```

**Question.** `retrieve` always answers `in_progress`, and `max_polls=2`. How many times is `sleep` called, and what is raised?

<details><summary>Answer</summary>

**Answer.** `sleep` is called twice (`[20, 20]`), then `TimeoutError: video v is still in_progress after 2 polls` is raised.

**Why.** Each loop pass sleeps, retrieves and counts one poll. After two polls the status is still not terminal, and line 100 raises on the third pass before sleeping again. Injecting `retrieve` and `sleep` is what lets this run offline in milliseconds.

**Check it** (from the repository root):

```bash
PYTHONPATH=src/python python - <<'EOF'
from trailhead_ai.ch10_image_request import poll_video
sleeps = []
try:
    poll_video(lambda video_id: {"id": video_id, "status": "in_progress"}, {"id": "v", "status": "queued"},
               sleeps.append, interval=20, max_polls=2)
except TimeoutError as error:
    print(f"TimeoutError: {error}")
print("sleeps:", sleeps)
EOF
```

Output:

```text
TimeoutError: video v is still in_progress after 2 polls
sleeps: [20, 20]
```

</details>
