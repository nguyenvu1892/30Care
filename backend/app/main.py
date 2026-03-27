from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import get_settings


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        docs_url="/docs",
        redoc_url="/redoc",
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Routers
    from app.api.auth import router as auth_router
    from app.api.products import router as products_router
    from app.api.routines import router as routines_router
    from app.api.users import router as users_router
    from app.api.ai import router as ai_router
    from app.api.chat import router as chat_router
    app.include_router(auth_router)
    app.include_router(products_router)
    app.include_router(routines_router)
    app.include_router(users_router)
    app.include_router(ai_router)
    app.include_router(chat_router)

    @app.get("/health", tags=["system"])
    async def health_check():
        return {"status": "healthy", "version": settings.APP_VERSION}

    return app


app = create_app()
