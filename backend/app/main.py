

"""Create the FastAPI application and register its routers and static frontend."""

from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.api.routes.health import router as health_router
from app.api.routes.pipeline import router as pipeline_router
from app.api.routes.support import router as support_router
from app.core.config import settings



# app = FastAPI(
#     title=settings.APP_NAME,
#     version=settings.APP_VERSION,
#     debug=settings.DEBUG,
#     description="Backend API for AI Agent Development Lab",
# )

# app.include_router(
#     health_router,
#     prefix=settings.API_PREFIX,
# )
# app.include_router(
#     support_router,
#     prefix=settings.API_PREFIX,
# )
# app.include_router(
#     pipeline_router,
#     prefix=settings.API_PREFIX,
# )

# frontend_directory = Path(__file__).parent / "static"
# if frontend_directory.is_dir():
#     class SPAStaticFiles(StaticFiles):
#         async def get_response(self, path: str, scope) -> Response:
#             if scope["path"].startswith("/api/"):
#                 raise HTTPException(status_code=404, detail="Not Found")
#             try:
#                 return await super().get_response(path, scope)
#             except HTTPException as error:
#                 if error.status_code == 404:
#                     return FileResponse(frontend_directory / "index.html")
#                 raise

#     app.mount(
#         "/",
#         SPAStaticFiles(directory=frontend_directory, html=True),
#         name="frontend",
#     )



class CachedStaticFiles(StaticFiles):
    """Serves hashed static assets with a 1-year immutable browser cache."""

    async def get_response(self, path: str, scope):
        response = await super().get_response(path, scope)
        if response.status_code == 200:
            response.headers["Cache-Control"] = "public, max-age=31536000, immutable"
        return response


def register_spa_frontend(app: FastAPI, static_dir: Path, api_prefix: str) -> None:
    """Encapsulates SPA static serving and routing state inside a closure."""
    if not static_dir.is_dir():
        return

    # Pre-compute paths and headers once at startup for the closure
    resolved_root = static_dir.resolve()
    index_file = resolved_root / "index.html"
    clean_api_prefix = api_prefix.strip("/")
    no_cache_headers = {
        "Cache-Control": "no-cache, no-store, must-revalidate",
        "Pragma": "no-cache",
        "Expires": "0",
    }

    # Mount hashed assets directory (e.g., Vite's dist/assets)
    assets_dir = resolved_root / "assets"
    if assets_dir.is_dir():
        app.mount("/assets", CachedStaticFiles(directory=assets_dir), name="assets")

    # Catch-all route for client-side SPA routing
    @app.get("/{full_path:path}", include_in_schema=False)
    async def serve_spa(full_path: str) -> FileResponse:
        # Guardrail: Prevent unknown API endpoints from returning index.html
        if clean_api_prefix and (
            full_path == clean_api_prefix or full_path.startswith(f"{clean_api_prefix}/")
        ):
            raise HTTPException(status_code=404, detail="Not Found")

        # Serve exact root static files if they exist (e.g., favicon.ico, robots.txt)
        if full_path:
            target_file = (resolved_root / full_path).resolve()
            if target_file.is_file() and target_file.is_relative_to(resolved_root):
                return FileResponse(
                    target_file,
                    headers={"Cache-Control": "public, max-age=3600"},
                )

        # Fallback to index.html with no-cache so deployments update immediately
        return FileResponse(index_file, headers=no_cache_headers)


# --- 1. Initialize FastAPI Application ---
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    debug=settings.DEBUG,
    description="Backend API for AI Agent Development Lab",
)

# --- 2. Add Production Middleware ---
app.add_middleware(GZipMiddleware, minimum_size=1000)

# --- 3. Register API Routers ---
for router in [health_router, support_router, pipeline_router]:
    app.include_router(router, prefix=settings.API_PREFIX)

# --- 4. Register Frontend SPA Handler (Must stay last) ---
register_spa_frontend(
    app=app,
    static_dir=Path(__file__).parent / "static",
    api_prefix=settings.API_PREFIX,
)
