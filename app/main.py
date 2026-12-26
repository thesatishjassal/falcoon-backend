from fastapi import FastAPI

from app.api.routes.health import router as health_router

app = FastAPI(
    title="Falcoon API",
    version="0.1.0",
    description="Falcoon backend API",
)
app.include_router(health_router)
