from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException

from app.api.dependencies import get_repository
from app.repositories.evaluation_repository import EvaluationRepository
from app.services.promotion_gate import PromotionGate


router = APIRouter(
    prefix="/evaluation-runs",
    tags=["evaluation-runs"],
)


@router.get("/{run_id}")
async def get_run(
    run_id: UUID,
    repo: EvaluationRepository = Depends(get_repository),
):
    run = await repo.get_run(run_id)
    if run is None:
        raise HTTPException(
            status_code=404,
            detail="run_not_found",
        )
    return run


@router.get("/{run_id}/promotion-decision")
async def promotion_decision(
    run_id: UUID,
    repo: EvaluationRepository = Depends(get_repository),
):
    run = await repo.get_run(run_id)
    if run is None:
        raise HTTPException(
            status_code=404,
            detail="run_not_found",
        )

    return PromotionGate().decide(run)
