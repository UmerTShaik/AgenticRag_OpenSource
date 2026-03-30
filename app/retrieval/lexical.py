import math
import re
from collections import Counter
from dataclasses import dataclass

from app.core.config import DEFAULT_TOP_K
from app.ingestion.chunker import Chunk


TOKEN_PATTERN = re.compile(r"\b[a-zA-Z0-9]{2,}\b")


@dataclass(slots=True)
class RetrievalResult:
    doc_id: str
    title: str
    chunk_id: str
    text: str
    score: float


class LexicalRetriever:
    """
    A very small retrieval layer built for learning.

    It uses TF-IDF-like scoring so the project stays dependency-light while
    preserving the concept of ranking chunks by evidence quality.
    """

    def __init__(self, chunks: list[Chunk], top_k: int = DEFAULT_TOP_K) -> None:
        self.chunks = chunks
        self.top_k = top_k
        self._doc_freq = self._build_document_frequency()

    def search(self, query: str) -> list[RetrievalResult]:
        # Search is intentionally deterministic here.
        # That makes it easier to learn ranking behavior before introducing
        # embeddings, vector stores, hybrid search, and rerankers.
        query_terms = self._tokenize(query)
        if not query_terms:
            return []

        ranked: list[RetrievalResult] = []
        for chunk in self.chunks:
            score = self._score_chunk(query_terms, chunk.text)
            if score <= 0:
                continue
            ranked.append(
                RetrievalResult(
                    doc_id=chunk.doc_id,
                    title=chunk.title,
                    chunk_id=chunk.chunk_id,
                    text=chunk.text,
                    score=round(score, 4),
                )
            )

        ranked.sort(key=lambda item: item.score, reverse=True)
        return ranked[: self.top_k]

    def _build_document_frequency(self) -> Counter:
        # Document frequency helps approximate how informative a term is.
        # Common terms contribute less; rarer terms contribute more.
        doc_freq: Counter = Counter()
        for chunk in self.chunks:
            for token in set(self._tokenize(chunk.text)):
                doc_freq[token] += 1
        return doc_freq

    def _score_chunk(self, query_terms: list[str], chunk_text: str) -> float:
        tokens = self._tokenize(chunk_text)
        if not tokens:
            return 0.0

        frequencies = Counter(tokens)
        total_terms = len(tokens)
        score = 0.0

        for term in query_terms:
            # This TF-IDF-like scoring is a teaching proxy for ranking.
            # Pitfall: lexical-only retrieval misses semantically similar text,
            # which is why production RAG often uses dense or hybrid retrieval.
            tf = frequencies[term] / total_terms
            idf = math.log((1 + len(self.chunks)) / (1 + self._doc_freq[term])) + 1
            score += tf * idf
        return score

    def _tokenize(self, text: str) -> list[str]:
        # Small tokenizer keeps dependencies low.
        # A stronger production tokenizer would consider language, stemming,
        # symbols, phrase matching, and possibly metadata-aware retrieval.
        return [token.lower() for token in TOKEN_PATTERN.findall(text)]
