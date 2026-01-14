"""FastAPI application entry point."""

from datetime import datetime
from typing import Literal

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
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
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

# Configure CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # Vite dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", response_model=HealthResponse, tags=["System"])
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


@app.get("/", tags=["System"])
async def root() -> dict[str, str]:
    """Root endpoint with API information."""
    return {
        "name": "QuizBuilder Pro API",
        "version": __version__,
        "docs": "/docs",
    }
