# Chapter 13: code-reading exercises

Read the code, answer the question on paper, then open the answer. Every snippet is copied exactly from the file and line range named above it. Every answer was checked by running the command shown under it; the output is the real output of that run. Run on 2026-12-14, macOS (Darwin x86_64), Python 3.15.2, pytest 9.2.0, from the repository root. No Azure call is made.

Commands use the macOS/Linux shell form. On Windows PowerShell set the path first, for example `$env:PYTHONPATH = "src/python;solutions/ch04"`, then run `python` and paste the lines (not run on Windows).

## 1. Escaping and nesting in SSML

`src/python/trailhead_ai/ch13_speech.py`, lines 19-39:

```python
def build_ssml(text, voice, lang="en-US", rate=None, pause_ms=None):
    """Return an SSML document that speaks `text` with one voice.

    `rate` is a prosody rate such as "-10%" or "slow". `pause_ms` adds a break before the text.
    The text is escaped, so a customer name such as "Smith & Sons" cannot break the XML.
    """
    if not text or not text.strip():
        raise ValueError("text is empty")
    if not voice:
        raise ValueError("voice is required")
    if pause_ms is not None and pause_ms < 0:
        raise ValueError("pause_ms cannot be negative")
    body = escape(text.strip())
    if rate:
        body = f"<prosody rate={quoteattr(rate)}>{body}</prosody>"
    if pause_ms:
        body = f'<break time="{int(pause_ms)}ms" />{body}'
    return (
        f'<speak version="1.0" xmlns="{SSML_NS}" xml:lang={quoteattr(lang)}>'
        f"<voice name={quoteattr(voice)}>{body}</voice></speak>"
    )
```

**Question.** What exact SSML does `build_ssml("Smith & Sons, your tent is ready.", "en-US-Ava:DragonHDLatestNeural", rate="-10%", pause_ms=500)` return? Is the break inside or outside the prosody element?

<details><summary>Answer</summary>

**Answer.** `<speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" xml:lang="en-US"><voice name="en-US-Ava:DragonHDLatestNeural"><break time="500ms" /><prosody rate="-10%">Smith &amp; Sons, your tent is ready.</prosody></voice></speak>`. The break is outside, before the prosody element.

**Why.** Line 31 escapes `&` to `&amp;` so the XML stays valid. Line 33 wraps the text in `prosody` first; line 35 then puts the break in front of that, so the pause happens before the slower speech starts. Both sit inside `voice`, inside `speak`.

**Check it** (from the repository root):

```bash
PYTHONPATH=src/python python - <<'EOF'
from trailhead_ai.ch13_speech import build_ssml
print(build_ssml("Smith & Sons, your tent is ready.", "en-US-Ava:DragonHDLatestNeural", rate="-10%", pause_ms=500))
EOF
```

Output:

```text
<speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" xml:lang="en-US"><voice name="en-US-Ava:DragonHDLatestNeural"><break time="500ms" /><prosody rate="-10%">Smith &amp; Sons, your tent is ready.</prosody></voice></speak>
```

</details>

## 2. Which transcription option?

`src/python/trailhead_ai/ch13_speech.py`, lines 79-87:

```python
def choose_transcription(live_stream, large_stored_volume=False):
    """Pick the transcription option from the documented scenario table.

    Live audio (captions, a voice agent) -> real-time. A stored file that needs a quick answer -> fast.
    Large volumes of stored audio (post-call analytics) -> batch.
    """
    if live_stream:
        return "real-time"
    return "batch" if large_stored_volume else "fast"
```

**Question.** Predict `choose_transcription(True, True)`, `choose_transcription(False)` and `choose_transcription(False, True)`.

<details><summary>Answer</summary>

**Answer.** `real-time fast batch`.

**Why.** Live audio always wins (line 85), whatever the volume. A stored file that needs a quick answer gets fast transcription; large volumes of stored audio get batch.

**Check it** (from the repository root):

```bash
PYTHONPATH=src/python python - <<'EOF'
from trailhead_ai.ch13_speech import choose_transcription
print(choose_transcription(True, True), choose_transcription(False), choose_transcription(False, True))
EOF
```

Output:

```text
real-time fast batch
```

</details>

## 3. A split product name

`solutions/ch13/wer.py`, lines 18-52:

```python
def word_error_rate(reference, hypothesis):
    """Compare a recognition result (hypothesis) with a human transcript (reference).

    Returns a dictionary with `substitutions`, `deletions`, `insertions`, `reference_words`, `wer`
    (a fraction, as the REST API reports it) and `percent` (as the portal shows it, one decimal).
    When several alignments have the same number of errors, a substitution is preferred, then a deletion.
    """
    ref, hyp = normalise(reference), normalise(hypothesis)
    if not ref:
        raise ValueError("the reference transcript has no words")
    rows, cols = len(ref) + 1, len(hyp) + 1
    cost = [[0] * cols for _ in range(rows)]
    for i in range(rows):
        cost[i][0] = i
    for j in range(cols):
        cost[0][j] = j
    for i in range(1, rows):
        for j in range(1, cols):
            same = ref[i - 1] == hyp[j - 1]
            cost[i][j] = min(cost[i - 1][j - 1] + (0 if same else 1), cost[i - 1][j] + 1, cost[i][j - 1] + 1)
    s = d = ins = 0
    i, j = len(ref), len(hyp)
    while i > 0 or j > 0:
        if i > 0 and j > 0 and cost[i][j] == cost[i - 1][j - 1] + (0 if ref[i - 1] == hyp[j - 1] else 1):
            s += ref[i - 1] != hyp[j - 1]
            i, j = i - 1, j - 1
        elif i > 0 and cost[i][j] == cost[i - 1][j] + 1:
            d += 1
            i -= 1
        else:
            ins += 1
            j -= 1
    wer = (s + d + ins) / len(ref)
    return {"substitutions": s, "deletions": d, "insertions": ins, "reference_words": len(ref),
            "wer": wer, "percent": round(wer * 100, 1)}
```

**Question.** The reference is `"rent the Ridgeline tent"` and the recognizer heard `"rent the ridge line tent"`. How many substitutions, deletions and insertions does `word_error_rate` count, and what is the WER?

<details><summary>Answer</summary>

**Answer.** 1 substitution, 0 deletions, 1 insertion; WER 0.5 (50.0 percent).

**Why.** The reference has 4 words and the recognition result has 5. The minimum edit distance is 2. When several alignments cost the same, the backtrace on lines 40-49 prefers a substitution, then a deletion: "Ridgeline" becomes "ridge" (substitution) and "line" is inserted. A custom speech model or a phrase list is how the course fixes product names like this one.

**Check it** (from the repository root):

```bash
PYTHONPATH=src/python:solutions/ch13 python - <<'EOF'
from wer import word_error_rate
print(word_error_rate("rent the Ridgeline tent", "rent the ridge line tent"))
EOF
```

Output:

```text
{'substitutions': 1, 'deletions': 0, 'insertions': 1, 'reference_words': 4, 'wer': 0.5, 'percent': 50.0}
```

</details>
