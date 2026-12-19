import re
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


def _tokenize(text: str) -> set[str]:
    tokens = re.findall(r"[a-zA-Z0-9àâäéèêëïîôùûüÿçœæ]+", text.lower())
    return {t for t in tokens if len(t) > 1 and t not in _STOPWORDS}


def retrieve_top_k(
    question: str,
    chunks: list[DocumentChunk],
    top_k: int = 3,
) -> list[ScoredChunk]:
    """Classe les segments par recouvrement lexical normalisé avec la question."""
    q_tokens = _tokenize(question)
    if not q_tokens or not chunks:
        return []

    scored: list[ScoredChunk] = []
    for chunk in chunks:
        c_tokens = _tokenize(chunk.text)
        if not c_tokens:
            continue
        overlap = len(q_tokens & c_tokens)
        if overlap == 0:
            continue
        score = overlap / len(q_tokens)
        scored.append(ScoredChunk(chunk=chunk, score=round(score, 4)))

    scored.sort(key=lambda item: item.score, reverse=True)
    return scored[:top_k]
