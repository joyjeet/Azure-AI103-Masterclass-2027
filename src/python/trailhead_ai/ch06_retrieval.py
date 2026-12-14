"""Chapter 6 offline helpers: the retrieval half of RAG without any Azure resource.

Runs with the standard library only. Nothing here calls Azure. The pieces mirror what the
documentation describes, in a deliberately small form:

- chunk_text:            fixed-size chunks with overlap (same idea as the Text Split skill,
                         textSplitMode "pages" with maximumPageLength and pageOverlapLength).
- load_corpus:           the Trailhead documents in data/docs as small chunks with stable ids.
- keyword_rank:          a term-count ranking. It is a teaching stand-in, NOT the BM25 algorithm.
- toy_embed/vector_rank: a hand-made "concept" vector. It is NOT an embedding model. It only
                         shows why a vector query can match text that shares no keyword.
- build_grounded_prompt: the "answer only from these sources" prompt of the classic RAG pattern.
- custom_skill_response: the request/response contract of a Custom Web API skill.

Reciprocal Rank Fusion is the chapter exercise (exercises/ch06, solutions/ch06).
"""
from __future__ import annotations

import math
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

from .paths import DOCS

STOPWORDS = frozenset(
    "a an and are as at be can do for from i if in is it my of on or the to we what when which with you your".split()
)


@dataclass(frozen=True)
class Chunk:
    """One retrievable unit: what a search document is in a chunked index."""

    id: str
    source: str
    title: str
    text: str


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


def join_chunks(chunks: list[str], overlap: int) -> str:
    """Rebuild the original text from chunk_text output (used to prove nothing is lost)."""
    if not chunks:
        return ""
    return chunks[0] + "".join(c[overlap:] for c in chunks[1:])


def load_corpus(docs_dir: Path = DOCS) -> list[Chunk]:
    """Read data/docs/*.md and return one Chunk per section, bullet or FAQ entry."""
    corpus: list[Chunk] = []
    for path in sorted(docs_dir.glob("*.md")):
        lines = path.read_text(encoding="utf-8").splitlines()
        doc_title = lines[0].lstrip("# ").strip()
        body = lines[1:]
        if any(line.startswith("## ") for line in body):
            sections: list[tuple[str, list[str]]] = []
            for line in body:
                if line.startswith("## "):
                    sections.append((line[3:].strip(), []))
                elif line.strip() and sections:
                    sections[-1][1].append(line.lstrip("- ").strip())
            units = [(title, " ".join(parts)) for title, parts in sections]
        else:
            units = [(doc_title, line.lstrip("- ").replace("**", "").strip()) for line in body if line.strip()]
        for n, (title, text) in enumerate(units, start=1):
            corpus.append(Chunk(id=f"{path.stem}-{n}", source=path.name, title=title, text=text))
    return corpus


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


# A tiny hand-made vocabulary of "concepts". A real embedding model learns thousands of
# dimensions from data; this table exists only so the idea can be run and tested offline.
CONCEPTS: dict[str, frozenset[str]] = {
    "refund": frozenset("refund refunded cancel cancellation cancellations money back".split()),
    "late": frozenset("late overdue delay delayed".split()),
    "cold": frozenset("cold winter snow freezing frost frostline minus insulated degrees".split()),
    "shelter": frozenset("tent tents shelter sleep sleeps people person dog".split()),
    "cooking": frozenset("stove stoves fuel canister canisters cook cooking gas boil".split()),
    "water": frozenset("kayak kayaks paddle water buoyancy boat wind winds".split()),
    "damage": frozenset("damage broken puncture punctured repair wet drying lost wear".split()),
    "delivery": frozenset("deliver delivery pick pickup collect shop km".split()),
}


def toy_embed(text: str) -> list[float]:
    """Count the words of each concept. The result plays the role of an embedding vector."""
    words = tokenize(text)
    return [float(sum(1 for w in words if w in vocabulary)) for vocabulary in CONCEPTS.values()]


def cosine_similarity(a: list[float], b: list[float]) -> float:
    """Cosine of the angle between two vectors; 0.0 when either vector is all zeros."""
    if len(a) != len(b):
        raise ValueError("vectors must have the same number of dimensions")
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(x * x for x in b))
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return sum(x * y for x, y in zip(a, b)) / (norm_a * norm_b)


def vector_rank(query: str, corpus: list[Chunk], k: int = 5) -> list[str]:
    """Return the ids of the k chunks whose toy vector is closest to the query vector."""
    query_vector = toy_embed(query)
    scored = []
    for position, chunk in enumerate(corpus):
        similarity = cosine_similarity(query_vector, toy_embed(chunk.title + " " + chunk.text))
        if similarity > 0:
            scored.append((-similarity, position, chunk.id))
    return [chunk_id for _, _, chunk_id in sorted(scored)[:k]]


GROUNDED_PROMPT = """You are the assistant of Trailhead Gear Rentals.
Answer the query using only the sources provided below.
Cite the source id in square brackets after each fact, for example [rental_policy-3].
If there isn't enough information below, say you don't know.
Query: {query}
Sources:
{sources}
"""


def build_grounded_prompt(query: str, chunks: list[Chunk]) -> str:
    """Put the retrieved chunks and the question into one prompt (the "augment" step)."""
    if not chunks:
        raise ValueError("no sources: do not call the model without grounding data")
    sources = "\n".join(f"[{c.id}] {c.title}: {c.text}" for c in chunks)
    return GROUNDED_PROMPT.format(query=query, sources=sources)


def custom_skill_response(request: dict, enrich: Callable[[dict], dict]) -> dict:
    """Apply `enrich` to every record of a Custom Web API skill request.

    The documented contract: the request has a top-level "values" array; every item has a
    "recordId" and a "data" object. The response has the same number of items, each with
    "recordId", "data", "errors" and "warnings" ("errors" and "warnings" may be null).
    A failure in one record becomes an error on that record, not a failed batch.
    """
    values = []
    for record in request["values"]:
        item = {"recordId": record["recordId"], "data": {}, "errors": None, "warnings": None}
        try:
            item["data"] = enrich(record["data"])
        except Exception as exc:  # one bad record must not fail the whole batch
            item["errors"] = [{"message": str(exc)}]
        values.append(item)
    return {"values": values}
