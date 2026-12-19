from pathlib import Path

from pydantic import BaseModel, Field


class Citation(BaseModel):
    source: str
    locator: str
    snippet: str


class RagResponse(BaseModel):
    status: str  # "answered" | "insufficient_evidence"
    answer: str
    citations: list[Citation] = Field(default_factory=list)


class ProfileConfig(BaseModel):
    name: str
    docs_dir: Path
    min_evidence_score: float = 0.35
