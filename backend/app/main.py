"""FastAPI application entry point for DocuMind.

This module only creates the application and registers routers. Route
implementations stay in ``app.api.v1`` so initialization remains separate from
endpoint behavior.
"""

from fastapi import FastAPI

from .api.v1.documents import router as documents_router
from .api.v1.health import router as health_router
from .core.config import settings

app = FastAPI(
    title=settings.project_name,
    description=settings.project_description,
    version=settings.version,
)

app.include_router(health_router, prefix=settings.api_v1_prefix)
app.include_router(documents_router, prefix=settings.api_v1_prefix)
