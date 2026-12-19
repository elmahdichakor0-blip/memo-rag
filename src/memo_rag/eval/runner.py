import json
from dataclasses import dataclass
from pathlib import Path

from memo_rag.answer.generator import build_response
from memo_rag.index.store import load_index
from memo_rag.retrieve.search import retrieve_top_k


@dataclass(frozen=True)
class EvalCaseResult:
    case_id: str
    profile: str
    passed: bool
    status: str
    expected_status: str
    top_source: str | None
    expected_source: str | None


@dataclass(frozen=True)
class EvalSummary:
    total: int
    passed: int
    hit_at_k: float
    abstention_accuracy: float
    results: list[EvalCaseResult]


def run_eval(
    dataset_path: Path,
    data_dir: Path = Path("data"),
    top_k: int = 3,
    min_score: float = 0.25,
) -> EvalSummary:
    """Évalue la recherche, les citations et l'abstention sur un jeu de cas JSON."""
    cases = json.loads(dataset_path.read_text(encoding="utf-8"))
    results: list[EvalCaseResult] = []

    answer_cases = 0
    answer_hits = 0
    abstention_cases = 0
    abstention_correct = 0

    for case in cases:
        profile = str(case["profile"])
        question = str(case["question"])
        expected_status = str(case["expected_status"])
        expected_source = case.get("expected_source")

        chunks = load_index(data_dir / profile / "index.json")
        scored = retrieve_top_k(question, chunks, top_k=top_k)
        response = build_response(scored, min_score=min_score)

        top_source = response.citations[0].source if response.citations else None
        status_ok = response.status == expected_status
        source_ok = (
            expected_source is None
            if expected_status == "insufficient_evidence"
            else top_source == expected_source
        )
        passed = status_ok and source_ok

        if expected_status == "answered":
            answer_cases += 1
            if passed:
                answer_hits += 1
        else:
            abstention_cases += 1
            if passed:
                abstention_correct += 1

        results.append(
            EvalCaseResult(
                case_id=str(case["id"]),
                profile=profile,
                passed=passed,
                status=response.status,
                expected_status=expected_status,
                top_source=top_source,
                expected_source=expected_source,
            )
        )

    total = len(results)
    passed_count = sum(1 for r in results if r.passed)
    hit_at_k = round(answer_hits / answer_cases, 4) if answer_cases else 1.0
    abstention_acc = round(abstention_correct / abstention_cases, 4) if abstention_cases else 1.0

    return EvalSummary(
        total=total,
        passed=passed_count,
        hit_at_k=hit_at_k,
        abstention_accuracy=abstention_acc,
        results=results,
    )
