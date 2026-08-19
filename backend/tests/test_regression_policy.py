from app.domain.models import EvalTask
from app.services.regression_policy import RegressionPolicy


def test_citation_absolute_threshold_blocks_release():
    result = RegressionPolicy().evaluate(
        task=EvalTask.CITATION,
        baseline=0.989,
        candidate=0.978,
    )

    assert result.passed is False
    assert result.delta < 0


def test_reasoning_improvement_passes():
    result = RegressionPolicy().evaluate(
        task=EvalTask.REASONING,
        baseline=0.938,
        candidate=0.951,
    )

    assert result.passed is True
