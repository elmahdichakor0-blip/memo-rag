from memo_rag.config import Citation, RagResponse
from memo_rag.retrieve.search import ScoredChunk


def build_response(
    results: list[ScoredChunk],
    min_score: float = 0.35,
) -> RagResponse:
    """Construit une réponse sourcée à partir des meilleurs extraits, ou s'abstient."""
    relevant = [item for item in results if item.score >= min_score]
    if not relevant:
        return RagResponse(
            status="insufficient_evidence",
            answer="Information non trouvée avec un niveau de preuve suffisant dans vos documents.",
            citations=[],
        )

    best = relevant[0].chunk
    citations = [
        Citation(
            source=item.chunk.source,
            locator=item.chunk.locator,
            snippet=item.chunk.text[:240],
        )
        for item in relevant
    ]
    return RagResponse(
        status="answered",
        answer=best.text,
        citations=citations,
    )
