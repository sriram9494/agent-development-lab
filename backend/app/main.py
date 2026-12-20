

"""Create the FastAPI application and register its routers and static frontend."""

from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.api.routes.health import router as health_router
from app.api.routes.pipeline import router as pipeline_router
from app.api.routes.support import router as support_router
from app.core.config import settings


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    debug=settings.DEBUG,
    description="Backend API for AI Agent Development Lab",
)

app.include_router(
    health_router,
    prefix=settings.API_PREFIX,
)
app.include_router(
    support_router,
    prefix=settings.API_PREFIX,
)
app.include_router(
    pipeline_router,
    prefix=settings.API_PREFIX,
)

frontend_directory = Path(__file__).parent / "static"
if frontend_directory.is_dir():
    app.mount(
        "/ui",
        StaticFiles(directory=frontend_directory, html=True),
        name="frontend",
    )


@app.get("/", tags=["Root"])
async def root():
    """Return basic application metadata from the root endpoint."""
    return {
        "application": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "message": "Welcome to Agent Development Lab"
    }
