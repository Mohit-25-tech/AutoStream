"""Local JSON-backed retrieval for the AutoStream knowledge base."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path


TOKEN_RE = re.compile(r"[a-zA-Z0-9]+")


@dataclass(frozen=True)
class KnowledgeChunk:
    id: str
    title: str
    content: str
    tags: list[str]


class LocalKnowledgeBase:
    def __init__(self, path: str | Path) -> None:
        source = Path(path)
        raw_docs = json.loads(source.read_text(encoding="utf-8"))
        self._chunks = [KnowledgeChunk(**item) for item in raw_docs]

    def retrieve(self, query: str, k: int = 2) -> list[KnowledgeChunk]:
        query_terms = set(self._tokenize(query))
        scored: list[tuple[int, KnowledgeChunk]] = []
        for chunk in self._chunks:
            doc_terms = set(self._tokenize(" ".join([chunk.title, chunk.content, " ".join(chunk.tags)])))
            overlap = len(query_terms & doc_terms)
            if overlap:
                scored.append((overlap, chunk))

        if not scored:
            return self._chunks[:k]

        scored.sort(key=lambda item: item[0], reverse=True)
        return [chunk for _, chunk in scored[:k]]

    def format_context(self, query: str, k: int = 2) -> str:
        matches = self.retrieve(query, k=k)
        return "\n".join(f"- {chunk.title}: {chunk.content}" for chunk in matches)

    @staticmethod
    def _tokenize(text: str) -> list[str]:
        return [token.lower() for token in TOKEN_RE.findall(text)]

