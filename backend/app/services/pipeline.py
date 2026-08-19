from __future__ import annotations

import json
import time
from typing import Protocol

import boto3

from app.domain.models import EvaluationCase, PipelineOutput
from app.settings import Settings


class EvaluationPipeline(Protocol):
    version: str

    def run(
        self,
        case: EvaluationCase,
    ) -> PipelineOutput:
        ...


class BedrockEvaluationPipeline:
    """
    Minimal Bedrock adapter.

    In production, routing can dispatch between Bedrock, Azure OpenAI,
    Vertex AI, or Mistral depending on task and policy.
    """

    def __init__(
        self,
        *,
        version: str,
        settings: Settings,
    ) -> None:
        self.version = version
        self.settings = settings
        self.client = boto3.client(
            "bedrock-runtime",
            region_name=settings.aws_region,
        )

    def run(
        self,
        case: EvaluationCase,
    ) -> PipelineOutput:
        started = time.perf_counter()

        response = self.client.converse(
            modelId=self.settings.bedrock_model_id,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "text": json.dumps(
                                case.input_payload,
                                ensure_ascii=False,
                            )
                        }
                    ],
                }
            ],
            inferenceConfig={
                "temperature": 0,
                "maxTokens": 2500,
            },
        )

        elapsed_ms = int(
            (time.perf_counter() - started) * 1000
        )

        raw_text = (
            response["output"]["message"]["content"][0]["text"]
        )

        # Intentionally thin boundary.
        # Production parsing would validate a typed task-specific schema.
        try:
            payload = json.loads(raw_text)
        except json.JSONDecodeError:
            payload = {"answer": raw_text}

        usage = response.get("usage", {})
        input_tokens = usage.get("inputTokens", 0)
        output_tokens = usage.get("outputTokens", 0)

        estimated_cost = (
            input_tokens * 0.000002
            + output_tokens * 0.000006
        )

        return PipelineOutput(
            answer=payload.get("answer"),
            citations=payload.get("citations", []),
            retrieved_ids=payload.get("retrieved_ids", []),
            abstained=payload.get("abstained", False),
            confidence=payload.get("confidence"),
            latency_ms=elapsed_ms,
            cost_eur=estimated_cost,
            raw=payload,
        )
