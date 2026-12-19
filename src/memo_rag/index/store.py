import json
from dataclasses import asdict
from pathlib import Path

from memo_rag.ingest.loader import DocumentChunk


def save_index(index_path: Path, chunks: list[DocumentChunk]) -> None:
    """Sauvegarde les segments indexés sur disque au format JSON."""
    index_path.parent.mkdir(parents=True, exist_ok=True)
    payload = [asdict(chunk) for chunk in chunks]
    index_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def load_index(index_path: Path) -> list[DocumentChunk]:
    """Charge l'index JSON local."""
    if not index_path.exists():
        return []
    raw = json.loads(index_path.read_text(encoding="utf-8"))
    return [DocumentChunk(**item) for item in raw]
