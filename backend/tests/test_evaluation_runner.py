from app.domain.models import (
    EvalTask,
    EvaluationCase,
    EvaluationDataset,
    PipelineOutput,
    RunStatus,
)
from app.services.evaluation_runner import EvaluationRunner
from tests.fakes import FakePipeline


def output(
    answer,
    *,
    confidence=0.95,
) -> PipelineOutput:
    return PipelineOutput(
        answer=answer,
        confidence=confidence,
        latency_ms=100,
        cost_eur=0.01,
    )


def test_high_confidence_regression_is_kept_as_blocking_case():
    case = EvaluationCase(
        id="case-42",
        task=EvalTask.REASONING,
        input_payload={},
        expected_output={
            "answer": "465000 EUR"
        },
    )

    dataset = EvaluationDataset(
        name="real-estate-core",
        version="v7",
        cases=[case],
    )

    baseline = FakePipeline(
        "v41",
        {
            "case-42": output(
                "465000 EUR"
            )
        },
    )

    candidate = FakePipeline(
        "v42",
        {
            "case-42": output(
                "420000 EUR",
                confidence=0.96,
            )
        },
    )

    run = EvaluationRunner().run(
        dataset=dataset,
        baseline=baseline,
        candidate=candidate,
    )

    assert "case-42" in run.blocking_case_ids
    assert run.status == RunStatus.BLOCKED
