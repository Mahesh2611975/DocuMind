"""Health-check routes for DocuMind."""

from fastapi import APIRouter

from ...core.config import settings

router = APIRouter(tags=["health"])

__all__ = ["router"]


@router.get("/health", response_model=dict[str, str])
def health_check() -> dict[str, str]:
    """Report that the application process is running."""
    return {
        "app": settings.project_name,
        "status": "healthy",
        "version": settings.version,
    }
