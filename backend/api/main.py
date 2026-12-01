"""FastAPI application: the server side of the client/server expert system."""

import os

import compat  # noqa: F401  (must precede any experta import)
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.routes import router

CORS_ENV_VAR = "INTERNREADY_CORS_ORIGINS"
DEFAULT_ORIGINS = ("http://localhost:5173", "http://127.0.0.1:5173")


def allowed_origins() -> list[str]:
    """Comma-separated origins from the environment, else the Vite dev origins."""
    configured = os.environ.get(CORS_ENV_VAR, "")
    origins = [o.strip() for o in configured.split(",") if o.strip()]
    return origins or list(DEFAULT_ORIGINS)


def create_app() -> FastAPI:
    application = FastAPI(
        title="InternReady Expert System API",
        description="Rule-based internship interview preparation advisor (Experta).",
        version="1.0.0",
    )
    application.add_middleware(
        CORSMiddleware,
        allow_origins=allowed_origins(),
        allow_methods=["GET", "POST"],
        allow_headers=["Content-Type"],
    )
    application.include_router(router)
    return application


app = create_app()
