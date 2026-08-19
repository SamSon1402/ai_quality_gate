from __future__ import annotations

from collections.abc import Callable

from app.domain.models import EvalTask, EvaluationCase, PipelineOutput


def exact_match(expected, actual) -> float:
    return 1.0 if expected == actual else 0.0


def extraction_score(
    case: EvaluationCase,
    output: PipelineOutput,
) -> float:
    expected = case.expected_output.get("fields", {})
    actual = output.answer or {}

    if not expected:
        return 1.0

    correct = sum(
        1
        for key, value in expected.items()
        if actual.get(key) == value
    )
    return correct / len(expected)


def retrieval_score(
    case: EvaluationCase,
    output: PipelineOutput,
) -> float:
    expected_ids = set(
        case.expected_output.get("required_document_ids", [])
    )
    if not expected_ids:
        return 1.0

    retrieved = set(output.retrieved_ids)
    return len(expected_ids & retrieved) / len(expected_ids)


def reasoning_score(
    case: EvaluationCase,
    output: PipelineOutput,
) -> float:
    expected = case.expected_output.get("answer")
    return exact_match(expected, output.answer)


def citation_score(
    case: EvaluationCase,
    output: PipelineOutput,
) -> float:
    expected = {
        (
            item.get("document_id"),
            item.get("page"),
        )
        for item in case.expected_output.get("citations", [])
    }

    actual = {
        (
            item.get("document_id"),
            item.get("page"),
        )
        for item in output.citations
    }

    if not expected:
        return 1.0 if not actual else 0.0

    return len(expected & actual) / len(expected)


def abstention_score(
    case: EvaluationCase,
    output: PipelineOutput,
) -> float:
    should_abstain = bool(
        case.expected_output.get("should_abstain")
    )
    return 1.0 if output.abstained == should_abstain else 0.0


SCORERS: dict[
    EvalTask,
    Callable[[EvaluationCase, PipelineOutput], float],
] = {
    EvalTask.EXTRACTION: extraction_score,
    EvalTask.RETRIEVAL: retrieval_score,
    EvalTask.REASONING: reasoning_score,
    EvalTask.CITATION: citation_score,
    EvalTask.ABSTENTION: abstention_score,
}


def score_case(
    case: EvaluationCase,
    output: PipelineOutput,
) -> float:
    return SCORERS[case.task](case, output)
