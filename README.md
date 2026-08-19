# Oguste — AI Quality Gate

Production-oriented reference implementation for evaluating high-stakes document AI before promotion to production.

The core problem:

> A model can improve on average and still become less safe for a legal transaction workflow.

This repository evaluates candidate pipelines against a production baseline across:

- structured extraction
- retrieval recall
- multi-document reasoning
- citation correctness
- abstention under insufficient evidence
- latency
- inference cost

It then applies explicit regression thresholds to decide whether a candidate can be promoted.

This is intentionally around 60% complete. The focus is the evaluation architecture and release-gating logic, not every production concern.

## Example

```text
production v41
candidate v42

reasoning         93.8 -> 95.1  PASS
retrieval         96.7 -> 97.5  PASS
extraction        97.2 -> 97.6  PASS
citation          98.9 -> 97.8  FAIL
abstention        90.4 -> 88.7  FAIL
latency p95       17.2 -> 13.4  PASS
cost / case       1.24 -> 0.81  PASS

promotion: BLOCKED
```

The release gate is blocked even though the candidate is faster, cheaper, and better on several tasks.

## Architecture

```text
Versioned evaluation dataset
           │
           ▼
      Evaluation runner
           │
           ├── baseline pipeline
           └── candidate pipeline
           │
           ▼
      Per-case observations
           │
           ├── extraction scorer
           ├── retrieval scorer
           ├── reasoning scorer
           ├── citation scorer
           ├── abstention scorer
           ├── latency
           └── cost
           │
           ▼
      Metric aggregation
           │
           ▼
      Regression policy
           │
     ┌─────┴─────┐
     ▼           ▼
   PASS        BLOCK
     │           │
     ▼           ▼
 promote     inspect traces
```

## Core design decisions

### 1. Evaluation is task-specific

A single "accuracy" number is not enough.

Citation correctness and abstention have different failure semantics from extraction or retrieval.

### 2. Safety-critical metrics can veto global improvement

If citation accuracy falls below the minimum threshold, promotion is blocked even when aggregate score increases.

### 3. Regression checks compare against both absolute and relative thresholds

Example:

```text
citation_accuracy >= 98.5%
AND
candidate >= baseline - 0.2%
```

This prevents accidental promotion when the baseline itself is already below a safe target.

### 4. Case-level traces are stored

A CTO should be able to answer:

- Which examples regressed?
- What did the baseline return?
- What did the candidate return?
- Was the failure retrieval, reasoning, citation, or abstention?
- Was the failure high confidence?

### 5. Dataset versions are first-class

A score without a stable evaluation set is not reproducible.

Every run records:

- dataset version
- model/pipeline version
- code revision
- thresholds
- timestamp
- cost
- latency
- case outcomes

### 6. Promotion is a deterministic policy decision

The LLM never decides whether a model should be deployed.

The promotion gate is plain Python and testable.

## Repository layout

```text
backend/
  app/
    api/routes/
    domain/
    repositories/
    services/
  tests/
  schema.sql
frontend/
  app/
  components/
  lib/
```

## Implemented

- FastAPI service
- evaluation run model
- versioned dataset model
- per-case observations
- metric aggregation
- task-specific scorers
- citation scoring
- abstention scoring
- regression thresholds
- release promotion gate
- blocking failure extraction
- AWS Bedrock pipeline adapter
- Postgres/Supabase persistence boundary
- report API
- thin Next.js run comparison UI
- tests for critical promotion behavior

## Deliberately unfinished

- full distributed runner
- SQS/Celery orchestration
- complete tracing store
- automatic dataset curation
- production Bedrock/Vertex/Azure routing
- Sentry/OpenTelemetry
- statistical significance testing
- judge-model calibration
- auth/RBAC
- Supabase RLS
- CI/CD integration
- Terraform/CDK
- complete frontend
- human labeling interface

## Local backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env
pytest
uvicorn app.main:app --reload
```

## Best files to show a CTO

1. `backend/app/services/regression_policy.py`
2. `backend/app/services/evaluation_runner.py`
3. `backend/app/services/scorers.py`
4. `backend/app/services/promotion_gate.py`
5. `backend/tests/test_promotion_gate.py`

The central engineering claim:

> High-stakes AI needs a release gate based on reproducible evaluations, not a few manually inspected prompts.
