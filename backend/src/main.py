from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.api.routes import router
from src.core.config import settings
from src.core.database import close_database_connections, create_tables
from src.services.bootstrap import ensure_default_admin
from src.core.database import async_session_maker
from src.services.mock_data import seed_mock_data


@asynccontextmanager
async def lifespan(_: FastAPI):
    await create_tables()
    await ensure_default_admin()
    if settings.seed_mock_on_startup:
        async with async_session_maker() as session:
            await seed_mock_data(session)
    try:
        yield
    finally:
        await close_database_connections()


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=settings.cors_allow_credentials,
    allow_methods=settings.cors_allow_methods,
    allow_headers=settings.cors_allow_headers,
)

app.include_router(router)


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}