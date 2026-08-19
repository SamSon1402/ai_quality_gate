from app.domain.models import (
    EvaluationCase,
    PipelineOutput,
)


class FakePipeline:
    def __init__(
        self,
        version: str,
        outputs: dict[str, PipelineOutput],
    ) -> None:
        self.version = version
        self.outputs = outputs

    def run(
        self,
        case: EvaluationCase,
    ) -> PipelineOutput:
        return self.outputs[case.id]
