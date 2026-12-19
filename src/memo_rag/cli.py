from pathlib import Path

import typer

from memo_rag.config import RagResponse

app = typer.Typer(
    name="memo-rag",
    help="Mémoire locale (perso / projet) avec citations vérifiables et abstention explicite.",
    no_args_is_help=True,
)


@app.command()
def init(profile: str = typer.Option("perso", help="Profil à initialiser (perso ou projet)")) -> None:
    """Crée les dossiers locaux pour un profil donné."""
    target = Path("data") / profile
    target.mkdir(parents=True, exist_ok=True)
    typer.echo(f"Profil initialisé : {target}")


@app.command()
def ingest(profile: str = typer.Option("perso", help="Profil à indexer")) -> None:
    """Indexe les documents du profil (implémentation à venir)."""
    typer.echo(f"[TODO] Ingestion pour le profil '{profile}'.")


@app.command()
def ask(
    question: str = typer.Argument(..., help="Question à poser aux documents"),
    profile: str = typer.Option("perso", help="Profil à interroger"),
) -> None:
    """Interroge le profil et retourne une réponse sourcée ou un refus explicite."""
    response = RagResponse(
        status="insufficient_evidence",
        answer=f"Index non encore construit pour le profil '{profile}'. Question reçue : {question}",
        citations=[],
    )
    typer.echo(response.model_dump_json(indent=2))


@app.command()
def eval(profile: str = typer.Option("perso", help="Profil à évaluer")) -> None:
    """Lance le jeu d'évaluation du profil (implémentation à venir)."""
    typer.echo(f"[TODO] Évaluation pour le profil '{profile}'.")


if __name__ == "__main__":
    app()
