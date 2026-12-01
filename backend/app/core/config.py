"""Application settings for DocuMind.

A frozen dataclass keeps this foundation explicit and dependency-free. The
values are shared by the FastAPI metadata and the health response so they
cannot drift apart.
"""

from dataclasses import dataclass
from pathlib import Path

__all__ = ["Settings", "settings"]


@dataclass(frozen=True)
class Settings:
    """Static settings used to initialize the application."""

    project_name: str = "DocuMind"
    project_description: str = (
        "Enterprise Knowledge Assistant powered by RAG, LangGraph and local LLMs."
    )
    version: str = "1.0.0"
    api_v1_prefix: str = "/api/v1"

    # Runtime paths are resolved relative to backend/, not the current shell.
    upload_dir: Path = Path(__file__).resolve().parents[2] / "data" / "uploads"
    max_upload_size_bytes: int = 20 * 1024 * 1024


settings = Settings()
