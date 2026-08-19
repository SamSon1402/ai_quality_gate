from app.domain.models import (
    EvalTask,
    EvaluationCase,
    PipelineOutput,
)
from app.services.scorers import (
    abstention_score,
    citation_score,
)


def test_citation_requires_correct_page():
    case = EvaluationCase(
        id="case-1",
        task=EvalTask.CITATION,
        input_payload={},
        expected_output={
            "citations": [
                {
                    "document_id": "avenant-2",
                    "page": 3,
                }
            ]
        },
    )

    output = PipelineOutput(
        citations=[
            {
                "document_id": "avenant-2",
                "page": 4,
            }
        ],
        latency_ms=100,
        cost_eur=0.01,
    )

    assert citation_score(case, output) == 0.0


def test_abstention_is_explicitly_scored():
    case = EvaluationCase(
        id="case-2",
        task=EvalTask.ABSTENTION,
        input_payload={},
        expected_output={
            "should_abstain": True
        },
    )

    output = PipelineOutput(
        answer="465000 EUR",
        abstained=False,
        confidence=0.91,
        latency_ms=100,
        cost_eur=0.01,
    )

    assert abstention_score(case, output) == 0.0
