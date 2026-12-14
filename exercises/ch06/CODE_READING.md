# Chapter 6: code-reading exercises

Read the code, answer the question on paper, then open the answer. Every snippet is copied exactly from the file and line range named above it. Every answer was checked by running the command shown under it; the output is the real output of that run. Run on 2026-12-14, macOS (Darwin x86_64), Python 3.15.2, pytest 9.2.0, from the repository root. No Azure call is made.

Commands use the macOS/Linux shell form. On Windows PowerShell set the path first, for example `$env:PYTHONPATH = "src/python;solutions/ch04"`, then run `python` and paste the lines (not run on Windows).

## 1. Chunk settings

`src/python/trailhead_ai/ch06_retrieval.py`, lines 42-65:

```python
def chunk_text(text: str, max_len: int = 300, overlap: int = 50) -> list[str]:
    """Split text into chunks of at most max_len characters.

    Each chunk after the first starts with the last `overlap` characters of the previous
    chunk, so a sentence cut at a boundary is still complete in one of the two chunks.
    A chunk ends on whitespace when that is possible, so words are not cut in half.
    """
    if max_len <= 0:
        raise ValueError("max_len must be positive")
    if overlap < 0 or overlap * 2 >= max_len:
        raise ValueError("overlap must be 0 or more and less than half of max_len")
    chunks: list[str] = []
    start = 0
    while start < len(text):
        end = min(start + max_len, len(text))
        if end < len(text):
            cut = text.rfind(" ", start + overlap + 1, end)
            if cut != -1:
                end = cut + 1
        chunks.append(text[start:end])
        if end == len(text):
            break
        start = end - overlap
    return chunks
```

**Question.** What does `chunk_text("Tents must be returned dry.", max_len=10, overlap=5)` do? And what list does `chunk_text("Tents must be returned dry.", max_len=12, overlap=2)` return?

<details><summary>Answer</summary>

**Answer.** The first call raises `ValueError: overlap must be 0 or more and less than half of max_len`. The second returns `['Tents must ', 't be ', 'e returned ', 'd dry.']`.

**Why.** Line 51 rejects `overlap * 2 >= max_len`: 5 * 2 = 10 is not less than 10. In the second call each chunk ends on a space when possible (lines 57-60), and each new chunk starts 2 characters before the end of the previous one (line 64), so `'t '` from "must " opens the second chunk. `join_chunks(chunks, 2)` rebuilds the original text exactly (checked: it returns True for this input).

**Check it** (from the repository root):

```bash
PYTHONPATH=src/python python - <<'EOF'
from trailhead_ai.ch06_retrieval import chunk_text
try:
    chunk_text("Tents must be returned dry.", max_len=10, overlap=5)
except ValueError as error:
    print(f"ValueError: {error}")
print(chunk_text("Tents must be returned dry.", max_len=12, overlap=2))
EOF
```

Output:

```text
ValueError: overlap must be 0 or more and less than half of max_len
['Tents must ', 't be ', 'e returned ', 'd dry.']
```

</details>

## 2. A perfect tie

`solutions/ch06/ch06_rrf_solution.py`, lines 12-18:

```python
def rrf_fuse(rankings: list[list[str]], k: int = 60) -> list[tuple[str, float]]:
    """Merge several ranked lists of ids into one list of (id, score), best first."""
    scores: dict[str, float] = {}
    for ranking in rankings:
        for rank, doc_id in enumerate(ranking, start=1):
            scores[doc_id] = scores.get(doc_id, 0.0) + 1.0 / (rank + k)
    return sorted(scores.items(), key=lambda pair: (-pair[1], pair[0]))
```

**Question.** Two rankers disagree completely: `rrf_fuse([["a", "b"], ["b", "a"]])`. What are the two scores, and which id is first?

<details><summary>Answer</summary>

**Answer.** Both score 0.032522 (1/61 + 1/62); `a` is first.

**Why.** Each id is first in one list and second in the other, so both get 1/(1+60) + 1/(2+60). The sum is the same, and line 18 sorts by `(-score, id)`, so the tie is broken alphabetically. Without the id in the sort key, the order of a tie would depend on the order of insertion into the dictionary.

**Check it** (from the repository root):

```bash
PYTHONPATH=src/python:solutions/ch06 python - <<'EOF'
from ch06_rrf_solution import rrf_fuse
for doc_id, score in rrf_fuse([["a", "b"], ["b", "a"]]):
    print(doc_id, f"{score:.6f}")
EOF
```

Output:

```text
a 0.032522
b 0.032522
```

</details>

## 3. Why the keyword ranking finds nothing

`src/python/trailhead_ai/ch06_retrieval.py`, lines 97-111:

```python
def tokenize(text: str) -> list[str]:
    """Lower-case words and numbers, without a few very common words."""
    return [t for t in re.findall(r"[a-z0-9]+", text.lower()) if t not in STOPWORDS]


def keyword_rank(query: str, corpus: list[Chunk]) -> list[str]:
    """Rank chunk ids by how often the query terms occur. Chunks with no match are left out."""
    terms = set(tokenize(query))
    scored = []
    for position, chunk in enumerate(corpus):
        words = tokenize(chunk.title + " " + chunk.text)
        score = sum(1 for w in words if w in terms)
        if score:
            scored.append((-score, position, chunk.id))
    return [chunk_id for _, _, chunk_id in sorted(scored)]
```

**Question.** `data/docs/rental_policy.md` has a section called Cancellations. Why does `keyword_rank("Can I get my money back if I cancel?", load_corpus())` return an empty list? Which query terms are left after `tokenize`?

<details><summary>Answer</summary>

**Answer.** After `tokenize` the terms are `['get', 'money', 'back', 'cancel']`, and no chunk contains any of these exact words.

**Why.** `can`, `i`, `my` and `if` are stopwords. The policy text says "Cancellations", "refund" and "refunded", which are different tokens from `cancel`, `money` and `back`: keyword matching does not know that they mean the same thing. That is the gap the toy vector ranking (and, in Azure AI Search, a vector query) fills, and why hybrid search returns `rental_policy-4` for this question.

**Check it** (from the repository root):

```bash
PYTHONPATH=src/python python - <<'EOF'
from trailhead_ai.ch06_retrieval import keyword_rank, load_corpus, tokenize
print(tokenize("Can I get my money back if I cancel?"))
print(keyword_rank("Can I get my money back if I cancel?", load_corpus()))
EOF
```

Output:

```text
['get', 'money', 'back', 'cancel']
[]
```

</details>
