"""FastAPI application entry point."""

import logging
import sys
from datetime import datetime
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel

from app import __version__
from app.api.quizzes import router as quiz_router
from app.api.chat import router as chat_router

# Configure logging to work with uvicorn
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)],
    force=True,  # Override any existing configuration
)

# Set log level for our app modules
logging.getLogger("app").setLevel(logging.INFO)

logger = logging.getLogger(__name__)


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


@app.on_event("startup")
async def startup_event():
    """Log application startup."""
    logger.info("✓ QuizBuilder Pro API v%s | Docs: /api/docs", __version__)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Log API requests (excluding static assets)."""
    # Only log API requests, skip static files
    if request.url.path.startswith("/api/"):
        try:
            response = await call_next(request)
            # Only log non-200 responses or important endpoints
            if response.status_code != 200 or request.url.path in ["/api/chat/generate"]:
                logger.info("%s %s - %d", request.method, request.url.path, response.status_code)
            return response
        except Exception as e:
            logger.error("%s %s - Error: %s", request.method, request.url.path, str(e))
            raise
    else:
        return await call_next(request)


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


# Register routers
app.include_router(quiz_router)
app.include_router(chat_router)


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
