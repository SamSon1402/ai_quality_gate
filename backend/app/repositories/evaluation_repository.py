import json
from uuid import UUID

import asyncpg

from app.domain.models import EvaluationRun


class EvaluationRepository:
    def __init__(
        self,
        pool: asyncpg.Pool,
    ) -> None:
        self.pool = pool

    async def save_run(
        self,
        run: EvaluationRun,
    ) -> None:
        await self.pool.execute(
            """
            insert into evaluation_runs(
              id,
              dataset_name,
              dataset_version,
              baseline_version,
              candidate_version,
              status,
              payload
            )
            values($1,$2,$3,$4,$5,$6,$7::jsonb)
            on conflict(id) do update
            set status = excluded.status,
                payload = excluded.payload,
                updated_at = now()
            """,
            run.id,
            run.dataset_name,
            run.dataset_version,
            run.baseline_version,
            run.candidate_version,
            run.status.value,
            run.model_dump_json(),
        )

    async def get_run(
        self,
        run_id: UUID,
    ) -> EvaluationRun | None:
        row = await self.pool.fetchrow(
            """
            select payload
            from evaluation_runs
            where id = $1
            """,
            run_id,
        )

        if row is None:
            return None

        return EvaluationRun.model_validate(
            json.loads(row["payload"])
        )
