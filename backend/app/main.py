"""FastAPI application entry point."""

from datetime import datetime
from pathlib import Path
from typing import Literal

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel

from app import __version__


class HealthResponse(BaseModel):
    """Health check response model."""

    status: Literal["ok", "degraded"]
    version: str
    timestamp: datetime


# Initialize FastAPI app
app = FastAPI(
    title="QuizBuilder Pro API",
    version=__version__,
    description="AI-augmented quiz creation platform with Time Travel capabilities",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json",
)


@app.get("/api/health", response_model=HealthResponse, tags=["System"])
async def health_check() -> HealthResponse:
    """
    Health check endpoint.

    Returns the health status of the API service.
    """
    return HealthResponse(
        status="ok",
        version=__version__,
        timestamp=datetime.now(),
    )


@app.get("/api", tags=["System"])
async def root() -> dict[str, str]:
    """Root endpoint with API information."""
    return {
        "name": "QuizBuilder Pro API",
        "version": __version__,
        "docs": "/api/docs",
    }


# Serve frontend static files
frontend_dist = Path(__file__).parent.parent.parent / "frontend" / "dist"
if frontend_dist.exists():
    app.mount("/assets", StaticFiles(directory=frontend_dist / "assets"), name="assets")

    @app.get("/", include_in_schema=False)
    async def serve_frontend() -> FileResponse:
        """Serve the frontend application."""
        return FileResponse(frontend_dist / "index.html")

    @app.get("/{full_path:path}", include_in_schema=False)
    async def serve_frontend_routes(full_path: str) -> FileResponse:
        """Serve the frontend for all non-API routes (SPA routing)."""
        file_path = frontend_dist / full_path
        if file_path.is_file():
            return FileResponse(file_path)
        return FileResponse(frontend_dist / "index.html")
