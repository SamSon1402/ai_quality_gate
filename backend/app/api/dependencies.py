import asyncpg
from fastapi import Request

from app.repositories.evaluation_repository import EvaluationRepository


def get_pool(request: Request) -> asyncpg.Pool:
    return request.app.state.db_pool


def get_repository(
    request: Request,
) -> EvaluationRepository:
    return EvaluationRepository(
        get_pool(request)
    )
