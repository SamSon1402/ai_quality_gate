from __future__ import annotations

from datetime import datetime
from enum import StrEnum
from typing import Any
from uuid import UUID, uuid4

from pydantic import BaseModel, Field


class EvalTask(StrEnum):
    EXTRACTION = "extraction"
    RETRIEVAL = "retrieval"
    REASONING = "reasoning"
    CITATION = "citation"
    ABSTENTION = "abstention"


class RunStatus(StrEnum):
    QUEUED = "queued"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    BLOCKED = "blocked"
    PROMOTABLE = "promotable"
    PROMOTED = "promoted"


class EvaluationCase(BaseModel):
    id: str
    task: EvalTask
    input_payload: dict[str, Any]
    expected_output: dict[str, Any]
    metadata: dict[str, Any] = Field(default_factory=dict)


class EvaluationDataset(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    name: str
    version: str
    cases: list[EvaluationCase]
    created_at: datetime = Field(default_factory=datetime.utcnow)


class PipelineOutput(BaseModel):
    answer: Any | None = None
    citations: list[dict[str, Any]] = Field(default_factory=list)
    retrieved_ids: list[str] = Field(default_factory=list)
    abstained: bool = False
    confidence: float | None = None
    latency_ms: int
    cost_eur: float
    raw: dict[str, Any] = Field(default_factory=dict)


class CaseObservation(BaseModel):
    case_id: str
    task: EvalTask
    baseline: PipelineOutput
    candidate: PipelineOutput
    baseline_score: float = Field(ge=0, le=1)
    candidate_score: float = Field(ge=0, le=1)
    regressed: bool = False
    regression_reason: str | None = None


class MetricResult(BaseModel):
    task: EvalTask
    baseline: float
    candidate: float
    delta: float
    absolute_threshold: float
    relative_tolerance: float
    passed: bool


class EvaluationRun(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    dataset_name: str
    dataset_version: str
    baseline_version: str
    candidate_version: str
    status: RunStatus = RunStatus.QUEUED
    metrics: list[MetricResult] = Field(default_factory=list)
    observations: list[CaseObservation] = Field(default_factory=list)
    blocking_case_ids: list[str] = Field(default_factory=list)
    total_cost_eur: float = 0.0
    baseline_p95_latency_ms: int | None = None
    candidate_p95_latency_ms: int | None = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
