# memo-rag

Mémoire locale (**perso** / **projet**) avec citations vérifiables et abstention explicite.

> **Principe :** ne pas inventer. Si la preuve dans les documents locaux est insuffisante, `memo-rag` renvoie `insufficient_evidence` au lieu d'halluciner.

## Démarrage rapide (3 commandes)

```bash
uv venv --python 3.12
uv pip install -e ".[dev]"
memo-rag ingest --profile perso
memo-rag ask "Quelle est la durée de la garantie ?" --profile perso
```

## Exemples de sortie

### Cas couvert (`answered`)

```json
{
  "status": "answered",
  "answer": "# Garantie ordinateur portable\n- Durée : 24 mois à compter de la date d'achat.\n- Couverture : panne matérielle hors casse accidentelle.",
  "citations": [
    {
      "source": "garantie.md",
      "locator": "Garantie ordinateur portable (L1-L3)",
      "snippet": "# Garantie ordinateur portable\n- Durée : 24 mois à compter de la date d'achat.\n- Couverture : panne matérielle hors casse accidentelle."
    }
  ]
}
```

### Cas hors-sujet (`insufficient_evidence`)

```json
{
  "status": "insufficient_evidence",
  "answer": "Information non trouvée avec un niveau de preuve suffisant dans vos documents.",
  "citations": []
}
```

## Commandes CLI

* `memo-rag init --profile perso` : crée `data/<profile>/`.
* `memo-rag ingest --profile perso` : découpe les fichiers `.md` / `.txt` en segments localisés et écrit `data/<profile>/index.json`.
* `memo-rag ask "<question>" --profile perso --min-score 0.35` : interroge l'index local et retourne un JSON strict.
* `memo-rag eval --profile perso` : placeholder pour la suite d'évaluation (Phase 3).

## Architecture actuelle (MVP / Phase 1)

```text
src/memo_rag/
├── cli.py               # Commandes Typer (init, ingest, ask, eval)
├── config.py            # Modèles Pydantic (Citation, RagResponse, ProfileConfig)
├── ingest/loader.py     # Découpage Markdown/TXT avec localisation (section + lignes)
├── index/store.py       # Persistance JSON locale
├── retrieve/search.py   # Recherche lexicale normalisée avec filtrage stopwords
└── answer/generator.py  # Construction de réponse + seuil d'abstention
```

## Contrôles qualité

```bash
ruff check .
mypy src
```

## Limites connues & roadmap

* **Phase 2 :** tests `pytest`, séparation stricte `perso/` vs `projet/`, recherche hybride (lexical + vectoriel).
* **Phase 3 :** jeu d'évaluation (`memo-rag eval`) intégré à la CI.
