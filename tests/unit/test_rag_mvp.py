from pathlib import Path

from memo_rag.answer.generator import build_response
from memo_rag.ingest.loader import load_chunks_from_dir
from memo_rag.retrieve.search import retrieve_top_k


def test_ingest_and_answer_with_citation() -> None:
    chunks = load_chunks_from_dir(Path("examples/perso"))
    assert len(chunks) == 1
    results = retrieve_top_k("Quelle est la durée de la garantie ?", chunks)
    response = build_response(results, min_score=0.35)
    assert response.status == "answered"
    assert response.citations[0].source == "garantie.md"


def test_abstains_when_no_evidence() -> None:
    chunks = load_chunks_from_dir(Path("examples/perso"))
    results = retrieve_top_k("Quel est le prix du billet de train ?", chunks)
    response = build_response(results, min_score=0.35)
    assert response.status == "insufficient_evidence"
    assert response.citations == []
