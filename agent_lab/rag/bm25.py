from __future__ import annotations

import math
import re
from dataclasses import dataclass


_TOKEN_RE = re.compile(r"[a-zA-Z0-9]+|[\u4e00-\u9fff]+")


def _tokenize(text: str) -> list[str]:
    tokens: list[str] = []
    for m in _TOKEN_RE.finditer(text.lower()):
        tokens.append(m.group(0))
    return tokens


@dataclass(frozen=True)
class BM25Index:
    doc_freq: dict[str, int]
    doc_len: list[int]
    avg_len: float
    corpus_tokens: list[list[str]]

    @classmethod
    def from_corpus(cls, docs: list[str]) -> "BM25Index":
        corpus_tokens: list[list[str]] = []
        df: dict[str, int] = {}
        lens: list[int] = []
        for d in docs:
            toks = _tokenize(d)
            corpus_tokens.append(toks)
            lens.append(len(toks))
            seen = set(toks)
            for t in seen:
                df[t] = df.get(t, 0) + 1
        avg = sum(lens) / max(1, len(lens))
        return cls(doc_freq=df, doc_len=lens, avg_len=avg, corpus_tokens=corpus_tokens)

    def search(self, query: str, k: int = 3, *, k1: float = 1.2, b: float = 0.75) -> list[int]:
        q = _tokenize(query)
        if not q:
            return []
        N = len(self.corpus_tokens)
        scores: list[tuple[int, float]] = []
        for i, doc in enumerate(self.corpus_tokens):
            score = 0.0
            dl = self.doc_len[i]
            denom_norm = k1 * (1.0 - b + b * (dl / (self.avg_len or 1.0)))
            tf: dict[str, int] = {}
            for t in doc:
                tf[t] = tf.get(t, 0) + 1
            for term in q:
                n = self.doc_freq.get(term, 0)
                if n == 0:
                    continue
                idf = math.log(1.0 + (N - n + 0.5) / (n + 0.5))
                f = tf.get(term, 0)
                if f == 0:
                    continue
                score += idf * (f * (k1 + 1.0)) / (f + denom_norm)
            scores.append((i, score))
        scores.sort(key=lambda x: x[1], reverse=True)
        return [i for i, s in scores[:k] if s > 0]

