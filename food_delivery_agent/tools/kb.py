from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from food_delivery_agent.rag.bm25 import BM25Index
from food_delivery_agent.rag.chunking import chunk_text


@dataclass(frozen=True)
class KBSearchResult:
    snippets: list[str]
    sources: list[str]


def _load_kb_docs(kb_dir: Path) -> list[tuple[str, str]]:
    docs: list[tuple[str, str]] = []
    for p in sorted(kb_dir.glob("*.md")):
        docs.append((p.name, p.read_text(encoding="utf-8")))
    return docs


def search_kb(kb_dir: Path, query: str, k: int = 3) -> KBSearchResult:
    docs = _load_kb_docs(kb_dir)
    if not docs:
        return KBSearchResult(snippets=[], sources=[])

    chunks: list[tuple[str, str]] = []
    for name, text in docs:
        for i, c in enumerate(chunk_text(text)):
            chunks.append((f"{name}#chunk{i+1}", c))

    idx = BM25Index.from_corpus([c for _, c in chunks])
    top = idx.search(query, k=k)
    if not top:
        # Fallback for queries with sparse token overlap (for example CJK queries).
        top = list(range(min(k, len(chunks))))

    snippets: list[str] = []
    sources: list[str] = []
    for rank in top:
        src, chunk = chunks[rank]
        snippets.append(chunk.strip().replace("\n", " ")[:280])
        sources.append(src)
    return KBSearchResult(snippets=snippets, sources=sources)


