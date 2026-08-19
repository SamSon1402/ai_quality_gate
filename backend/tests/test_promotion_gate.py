from app.domain.models import (
    EvalTask,
    EvaluationRun,
    MetricResult,
    RunStatus,
)
from app.services.promotion_gate import PromotionGate


def metric(
    task: EvalTask,
    passed: bool,
) -> MetricResult:
    return MetricResult(
        task=task,
        baseline=0.98,
        candidate=0.98,
        delta=0.0,
        absolute_threshold=0.97,
        relative_tolerance=0.002,
        passed=passed,
    )


def test_failed_safety_metric_blocks_promotion():
    run = EvaluationRun(
        dataset_name="real-estate-core",
        dataset_version="v7",
        baseline_version="v41",
        candidate_version="v42",
        status=RunStatus.BLOCKED,
        metrics=[
            metric(
                EvalTask.EXTRACTION,
                True,
            ),
            metric(
                EvalTask.CITATION,
                False,
            ),
        ],
    )

    decision = PromotionGate().decide(run)

    assert decision.allowed is False
    assert any(
        "citation" in reason
        for reason in decision.reasons
    )


def test_promotable_run_with_no_blockers_is_allowed():
    run = EvaluationRun(
        dataset_name="real-estate-core",
        dataset_version="v7",
        baseline_version="v41",
        candidate_version="v42",
        status=RunStatus.PROMOTABLE,
        metrics=[
            metric(EvalTask.EXTRACTION, True),
            metric(EvalTask.CITATION, True),
            metric(EvalTask.ABSTENTION, True),
        ],
        blocking_case_ids=[],
    )

    decision = PromotionGate().decide(run)

    assert decision.allowed is True
    assert decision.reasons == []
