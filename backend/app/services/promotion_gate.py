from __future__ import annotations

from dataclasses import dataclass

from app.domain.models import EvaluationRun, RunStatus


@dataclass(frozen=True)
class PromotionDecision:
    allowed: bool
    reasons: list[str]


class PromotionGate:
    """Final deterministic deployment decision."""

    def decide(
        self,
        run: EvaluationRun,
    ) -> PromotionDecision:
        reasons: list[str] = []

        if run.status != RunStatus.PROMOTABLE:
            reasons.append(
                f"run_status={run.status.value}"
            )

        failed_metrics = [
            metric.task.value
            for metric in run.metrics
            if not metric.passed
        ]
        if failed_metrics:
            reasons.append(
                "failed_metrics="
                + ",".join(sorted(failed_metrics))
            )

        if run.blocking_case_ids:
            reasons.append(
                f"blocking_cases={len(run.blocking_case_ids)}"
            )

        return PromotionDecision(
            allowed=not reasons,
            reasons=reasons,
        )
