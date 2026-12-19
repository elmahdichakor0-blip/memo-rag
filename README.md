# memo-rag

[![CI](https://github.com/elmahdichakor0-blip/memo-rag/actions/workflows/ci.yml/badge.svg)](https://github.com/elmahdichakor0-blip/memo-rag/actions/workflows/ci.yml)

Mémoire locale (**perso** / **projet**) avec citations vérifiables et abstention explicite.

> **Règle d'ingénierie :** ne pas inventer. Si la preuve dans les documents locaux est insuffisante, `memo-rag` renvoie `insufficient_evidence` au lieu d'halluciner.

## Démarrage rapide (3 commandes)

```bash
uv venv --python 3.12
uv pip install -e ".[dev]"
memo-rag ingest --profile perso
memo-rag ask "Quelle est la durée de la garantie ?" --profile perso
```

## Isolation des profils

- `examples/perso/` & `data/perso/` : notes, garanties, notices et documents quotidiens.
- `examples/projet/` & `data/projet/` : spécifications, architecture, décisions techniques.

Chaque profil possède son propre index JSON local (`data/<profile>/index.json`), sans mélange inter-profils.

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

## Évaluation automatique (`memo-rag eval`)

`memo-rag` vérifie la récupération, la source citée et l'abstention sur `evals/dataset.json` :

```bash
memo-rag ingest --profile perso
memo-rag ingest --profile projet
memo-rag eval
```

Métriques retournées : `total`, `passed`, `hit_at_k`, `abstention_accuracy` (et code de sortie `1` en cas de régression).

## Architecture

```text
src/memo_rag/
├── cli.py               # Commandes Typer : init, ingest, ask, eval
├── config.py            # Contrats Pydantic (Citation, RagResponse, ProfileConfig)
├── ingest/loader.py     # Découpage Markdown/TXT avec localisation (section + lignes)
├── index/store.py       # Persistance JSON locale par profil
├── retrieve/search.py   # Scoring BM25 normalisé + filtrage stopwords
├── answer/generator.py  # Construction de réponse + seuil d'abstention
└── eval/runner.py       # Évaluation multi-profils (Hit@k, abstention)
```

## Qualité & CI

```bash
ruff check .
mypy src
pytest -v
```

Toutes ces étapes tournent automatiquement sur GitHub Actions (`push` et `pull_request` sur `main`).

## Limites connues

- Support actuel limité aux fichiers `.md` et `.txt` (pas encore de PDF natif ni d'embeddings denses/reranker).
- Le score BM25 normalisé reste sensible aux questions très courtes ou reformulées sans mots-clés communs.