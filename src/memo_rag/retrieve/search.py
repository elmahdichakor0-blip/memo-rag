import math
import re
from collections import Counter
from dataclasses import dataclass

from memo_rag.ingest.loader import DocumentChunk

_STOPWORDS = {
    "le", "la", "les", "un", "une", "des", "de", "du", "et", "est",
    "que", "qui", "quoi", "quel", "quelle", "quels", "quelles", "dans",
    "pour", "sur", "par", "avec", "sans", "ce", "cette", "ces", "mon",
    "ma", "mes", "son", "sa", "ses", "the", "a", "an", "of", "in", "is",
}


@dataclass(frozen=True)
class ScoredChunk:
    chunk: DocumentChunk
    score: float


def _tokenize(text: str) -> list[str]:
    tokens = re.findall(r"[a-zA-Z0-9àâäéèêëïîôùûüÿçœæ]+", text.lower())
    return [t for t in tokens if len(t) > 1 and t not in _STOPWORDS]


def retrieve_top_k(
    question: str,
    chunks: list[DocumentChunk],
    top_k: int = 3,
    k1: float = 1.5,
    b: float = 0.75,
) -> list[ScoredChunk]:
    """Classe les segments avec BM25 normalisé (0 à 1) pour conserver le seuil d'abstention."""
    q_tokens = set(_tokenize(question))
    if not q_tokens or not chunks:
        return []

    doc_tokens = [_tokenize(c.text) for c in chunks]
    doc_freqs: Counter[str] = Counter()
    for tokens in doc_tokens:
        for token in set(tokens):
            doc_freqs[token] += 1

    n_docs = len(chunks)
    avgdl = sum(len(t) for t in doc_tokens) / n_docs or 1.0

    raw_scores: list[tuple[DocumentChunk, float]] = []
    for chunk, tokens in zip(chunks, doc_tokens, strict=True):
        if not tokens:
            continue
        tf_counts = Counter(tokens)
        dl = len(tokens)
        score = 0.0
        for term in q_tokens:
            tf = tf_counts.get(term, 0)
            if tf == 0:
                continue
            df = doc_freqs[term]
            idf = math.log(1 + (n_docs - df + 0.5) / (df + 0.5))
            denom = tf + k1 * (1 - b + b * dl / avgdl)
            score += idf * (tf * (k1 + 1)) / denom
        if score > 0:
            raw_scores.append((chunk, score))

    if not raw_scores:
        return []

    max_possible = sum(
        math.log(1 + (n_docs - doc_freqs[t] + 0.5) / (doc_freqs[t] + 0.5)) * (k1 + 1)
        for t in q_tokens
        if doc_freqs[t] > 0
    ) or 1.0

    scored = [
        ScoredChunk(chunk=chunk, score=round(min(score / max_possible, 1.0), 4))
        for chunk, score in raw_scores
    ]
    scored.sort(key=lambda item: item.score, reverse=True)
    return scored[:top_k]
