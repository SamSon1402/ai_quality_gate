from __future__ import annotations

from dataclasses import dataclass

from app.domain.models import EvalTask, MetricResult


@dataclass(frozen=True)
class MetricPolicy:
    absolute_threshold: float
    relative_tolerance: float


DEFAULT_POLICIES: dict[EvalTask, MetricPolicy] = {
    EvalTask.EXTRACTION: MetricPolicy(
        absolute_threshold=0.97,
        relative_tolerance=0.003,
    ),
    EvalTask.RETRIEVAL: MetricPolicy(
        absolute_threshold=0.96,
        relative_tolerance=0.005,
    ),
    EvalTask.REASONING: MetricPolicy(
        absolute_threshold=0.94,
        relative_tolerance=0.005,
    ),
    EvalTask.CITATION: MetricPolicy(
        absolute_threshold=0.985,
        relative_tolerance=0.002,
    ),
    EvalTask.ABSTENTION: MetricPolicy(
        absolute_threshold=0.90,
        relative_tolerance=0.002,
    ),
}


class RegressionPolicy:
    """Deterministic release policy for task-level AI metrics."""

    def __init__(
        self,
        policies: dict[EvalTask, MetricPolicy] | None = None,
    ) -> None:
        self.policies = policies or DEFAULT_POLICIES

    def evaluate(
        self,
        *,
        task: EvalTask,
        baseline: float,
        candidate: float,
    ) -> MetricResult:
        policy = self.policies[task]

        absolute_pass = (
            candidate >= policy.absolute_threshold
        )
        relative_pass = (
            candidate >= baseline - policy.relative_tolerance
        )

        return MetricResult(
            task=task,
            baseline=baseline,
            candidate=candidate,
            delta=candidate - baseline,
            absolute_threshold=policy.absolute_threshold,
            relative_tolerance=policy.relative_tolerance,
            passed=absolute_pass and relative_pass,
        )
