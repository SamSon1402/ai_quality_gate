from __future__ import annotations

from math import ceil
from statistics import mean

from app.domain.models import (
    CaseObservation,
    EvaluationDataset,
    EvaluationRun,
    RunStatus,
)
from app.services.metrics import aggregate_metrics
from app.services.pipeline import EvaluationPipeline
from app.services.scorers import score_case


def percentile(values: list[int], q: float) -> int:
    if not values:
        return 0

    ordered = sorted(values)
    index = max(
        0,
        min(
            len(ordered) - 1,
            ceil(q * len(ordered)) - 1,
        ),
    )
    return ordered[index]


class EvaluationRunner:
    def run(
        self,
        *,
        dataset: EvaluationDataset,
        baseline: EvaluationPipeline,
        candidate: EvaluationPipeline,
    ) -> EvaluationRun:
        observations: list[CaseObservation] = []

        for case in dataset.cases:
            baseline_output = baseline.run(case)
            candidate_output = candidate.run(case)

            baseline_score = score_case(
                case,
                baseline_output,
            )
            candidate_score = score_case(
                case,
                candidate_output,
            )

            regressed = candidate_score < baseline_score

            observations.append(
                CaseObservation(
                    case_id=case.id,
                    task=case.task,
                    baseline=baseline_output,
                    candidate=candidate_output,
                    baseline_score=baseline_score,
                    candidate_score=candidate_score,
                    regressed=regressed,
                    regression_reason=(
                        "candidate_score_below_baseline"
                        if regressed
                        else None
                    ),
                )
            )

        metrics = aggregate_metrics(observations)

        blocking_case_ids = [
            observation.case_id
            for observation in observations
            if (
                observation.regressed
                and observation.candidate.confidence is not None
                and observation.candidate.confidence >= 0.85
            )
        ]

        blocked_metrics = [
            metric
            for metric in metrics
            if not metric.passed
        ]

        status = (
            RunStatus.BLOCKED
            if blocked_metrics
            else RunStatus.PROMOTABLE
        )

        return EvaluationRun(
            dataset_name=dataset.name,
            dataset_version=dataset.version,
            baseline_version=baseline.version,
            candidate_version=candidate.version,
            status=status,
            metrics=metrics,
            observations=observations,
            blocking_case_ids=blocking_case_ids,
            total_cost_eur=sum(
                observation.baseline.cost_eur
                + observation.candidate.cost_eur
                for observation in observations
            ),
            baseline_p95_latency_ms=percentile(
                [
                    observation.baseline.latency_ms
                    for observation in observations
                ],
                0.95,
            ),
            candidate_p95_latency_ms=percentile(
                [
                    observation.candidate.latency_ms
                    for observation in observations
                ],
                0.95,
            ),
        )
