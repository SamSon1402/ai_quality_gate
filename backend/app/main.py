from contextlib import asynccontextmanager

import asyncpg
from fastapi import FastAPI

from app.api.routes.health import router as health_router
from app.api.routes.runs import router as runs_router
from app.settings import get_settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    app.state.db_pool = await asyncpg.create_pool(
        settings.database_url,
        min_size=1,
        max_size=10,
    )
    try:
        yield
    finally:
        await app.state.db_pool.close()


app = FastAPI(
    title="Oguste AI Quality Gate",
    version="0.1.0",
    lifespan=lifespan,
)

app.include_router(health_router)
app.include_router(runs_router)
