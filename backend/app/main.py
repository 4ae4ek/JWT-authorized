from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse

from app.core.config import settings
from app.api.routes.auth import router as auth_router


def create_app() -> FastAPI:
    app = FastAPI(title=settings.app_name)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=[origin.strip() for origin in settings.cors_origins.split(",") if origin],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(auth_router, prefix="/api")

    @app.get("/health")
    def health():
        return {"status": "ok"}

    app.mount("/web", StaticFiles(directory="backend/app/web", html=True), name="web")

    @app.get("/")
    def index_redirect():
        return RedirectResponse(url="/web/")

    return app


app = create_app()


