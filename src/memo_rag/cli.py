import json
from dataclasses import asdict
from pathlib import Path

import typer

from memo_rag.answer.generator import build_response
from memo_rag.eval.runner import run_eval
from memo_rag.index.store import load_index, save_index
from memo_rag.ingest.loader import load_chunks_from_dir
from memo_rag.retrieve.search import retrieve_top_k

app = typer.Typer(
    name="memo-rag",
    help="Mémoire locale (perso / projet) avec citations vérifiables et abstention explicite.",
    no_args_is_help=True,
)


def _resolve_docs_dir(profile: str) -> Path:
    data_dir = Path("data") / profile
    if data_dir.exists() and any(p.suffix.lower() in {".md", ".txt"} for p in data_dir.rglob("*")):
        return data_dir
    return Path("examples") / profile


@app.command()
def init(profile: str = typer.Option("perso", help="Profil à initialiser (perso ou projet)")) -> None:
    """Crée les dossiers locaux pour un profil donné."""
    target = Path("data") / profile
    target.mkdir(parents=True, exist_ok=True)
    typer.echo(f"Profil initialisé : {target}")


@app.command()
def ingest(profile: str = typer.Option("perso", help="Profil à indexer")) -> None:
    """Indexe les documents du profil en segments localisés."""
    docs_dir = _resolve_docs_dir(profile)
    chunks = load_chunks_from_dir(docs_dir)
    index_path = Path("data") / profile / "index.json"
    save_index(index_path, chunks)
    typer.echo(f"Indexé {len(chunks)} segment(s) depuis '{docs_dir}' -> '{index_path}'")


@app.command()
def ask(
    question: str = typer.Argument(..., help="Question à poser aux documents"),
    profile: str = typer.Option("perso", help="Profil à interroger"),
    min_score: float = typer.Option(0.35, help="Seuil minimal de preuve"),
) -> None:
    """Interroge le profil et retourne une réponse sourcée ou un refus explicite."""
    index_path = Path("data") / profile / "index.json"
    chunks = load_index(index_path)
    results = retrieve_top_k(question, chunks)
    response = build_response(results, min_score=min_score)
    typer.echo(response.model_dump_json(indent=2))


@app.command()
def eval(
    dataset: Path = typer.Option(Path("evals/dataset.json"), help="Chemin du jeu d'évaluation"),
    min_score: float = typer.Option(0.25, help="Seuil minimal de preuve"),
) -> None:
    """Lance le jeu d'évaluation multi-profils et affiche les métriques."""
    summary = run_eval(dataset_path=dataset, min_score=min_score)
    typer.echo(json.dumps(asdict(summary), ensure_ascii=False, indent=2))
    if summary.passed < summary.total:
        raise typer.Exit(code=1)


if __name__ == "__main__":
    app()
