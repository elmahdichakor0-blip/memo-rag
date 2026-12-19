from pathlib import Path

from memo_rag.eval.runner import run_eval
from memo_rag.index.store import save_index
from memo_rag.ingest.loader import load_chunks_from_dir


def test_eval_suite_passes_on_examples(tmp_path: Path) -> None:
    for profile in ("perso", "projet"):
        chunks = load_chunks_from_dir(Path("examples") / profile)
        save_index(tmp_path / profile / "index.json", chunks)

    summary = run_eval(
        dataset_path=Path("evals/dataset.json"),
        data_dir=tmp_path,
        min_score=0.25,
    )
    assert summary.total == 4
    assert summary.passed == 4
    assert summary.hit_at_k == 1.0
    assert summary.abstention_accuracy == 1.0
