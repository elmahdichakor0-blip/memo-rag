from dataclasses import dataclass
from pathlib import Path

SUPPORTED_EXTENSIONS = {".md", ".txt"}


@dataclass(frozen=True)
class DocumentChunk:
    source: str
    locator: str
    text: str


def load_chunks_from_dir(docs_dir: Path, max_chars: int = 600) -> list[DocumentChunk]:
    """Charge et découpe les fichiers .md et .txt d'un dossier avec localisation."""
    if not docs_dir.exists():
        return []

    chunks: list[DocumentChunk] = []
    files = sorted(
        p for p in docs_dir.rglob("*") if p.is_file() and p.suffix.lower() in SUPPORTED_EXTENSIONS
    )

    for path in files:
        content = path.read_text(encoding="utf-8")
        lines = content.splitlines()
        buffer: list[str] = []
        start_line = 1
        current_section = "intro"

        for idx, line in enumerate(lines, start=1):
            stripped = line.strip()
            if stripped.startswith("#"):
                if buffer:
                    text = "\n".join(buffer).strip()
                    if text:
                        chunks.append(
                            DocumentChunk(
                                source=str(path.relative_to(docs_dir)),
                                locator=f"{current_section} (L{start_line}-L{idx - 1})",
                                text=text,
                            )
                        )
                    buffer = []
                current_section = stripped.lstrip("#").strip() or "section"
                start_line = idx
                buffer.append(line)
                continue

            if not buffer:
                start_line = idx
            buffer.append(line)

            if sum(len(x) + 1 for x in buffer) >= max_chars:
                text = "\n".join(buffer).strip()
                if text:
                    chunks.append(
                        DocumentChunk(
                            source=str(path.relative_to(docs_dir)),
                            locator=f"{current_section} (L{start_line}-L{idx})",
                            text=text,
                        )
                    )
                buffer = []

        if buffer:
            text = "\n".join(buffer).strip()
            if text:
                chunks.append(
                    DocumentChunk(
                        source=str(path.relative_to(docs_dir)),
                        locator=f"{current_section} (L{start_line}-L{len(lines)})",
                        text=text,
                    )
                )

    return chunks
