from pathlib import Path

from memo_rag.answer.generator import build_response
from memo_rag.ingest.loader import load_chunks_from_dir
from memo_rag.retrieve.search import retrieve_top_k


def test_projet_profile_answers_architecture_question() -> None:
    chunks = load_chunks_from_dir(Path("examples/projet"))
    assert len(chunks) == 1
    results = retrieve_top_k("Quels sont les endpoints de l'API ?", chunks)
    response = build_response(results, min_score=0.25)
    assert response.status == "answered"
    assert response.citations[0].source == "architecture.md"


def test_profiles_are_isolated() -> None:
    perso_chunks = load_chunks_from_dir(Path("examples/perso"))
    results = retrieve_top_k("Quels sont les endpoints de l'API ?", perso_chunks)
    response = build_response(results, min_score=0.25)
    assert response.status == "insufficient_evidence"
    assert response.citations == []
