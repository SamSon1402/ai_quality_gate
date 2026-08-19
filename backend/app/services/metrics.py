from __future__ import annotations

from collections import defaultdict
from statistics import mean

from app.domain.models import (
    CaseObservation,
    EvalTask,
    MetricResult,
)
from app.services.regression_policy import RegressionPolicy


def aggregate_metrics(
    observations: list[CaseObservation],
    policy: RegressionPolicy | None = None,
) -> list[MetricResult]:
    policy = policy or RegressionPolicy()

    grouped: dict[EvalTask, list[CaseObservation]] = defaultdict(list)
    for observation in observations:
        grouped[observation.task].append(observation)

    results: list[MetricResult] = []

    for task, task_observations in grouped.items():
        baseline = mean(
            obs.baseline_score
            for obs in task_observations
        )
        candidate = mean(
            obs.candidate_score
            for obs in task_observations
        )

        results.append(
            policy.evaluate(
                task=task,
                baseline=baseline,
                candidate=candidate,
            )
        )

    return sorted(results, key=lambda item: item.task.value)
