"""FastAPI application: registers the error handlers and every module router under /api/v1."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.auth.router import router as auth_router
from app.catalog.router import router as catalog_router
from app.collection.router import router as collection_router
from app.core.config import get_settings
from app.core.errors import register_error_handlers
from app.messaging.router import router as messaging_router
from app.offers.router import router as offers_router
from app.pricing.router import router as pricing_router
from app.pricing.scheduler import create_scheduler
from app.system.router import router as system_router
from app.users.router import router as users_router

API_PREFIX = "/api/v1"


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    """Start the daily price job with the API and stop it on shutdown."""
    settings = get_settings()
    scheduler = create_scheduler(settings) if settings.price_job_enabled else None
    if scheduler:
        scheduler.start()
    try:
        yield
    finally:
        if scheduler:
            scheduler.shutdown(wait=False)


def create_app() -> FastAPI:
    app = FastAPI(
        lifespan=lifespan,
        title="CollecTree API",
        version="0.3.0",
        docs_url=f"{API_PREFIX}/docs",
        openapi_url=f"{API_PREFIX}/openapi.json",
    )
    register_error_handlers(app)
    for router in (
        system_router,
        auth_router,
        catalog_router,
        collection_router,
        pricing_router,
        users_router,
        messaging_router,
        offers_router,
    ):
        app.include_router(router, prefix=API_PREFIX)
    return app


app = create_app()
