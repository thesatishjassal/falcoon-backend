from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.api.routes.health import router as health_router
from app.core.errors import APIError
from app.core.request_context import RequestIdMiddleware
from app.modules.admin.router import router as admin_router
from app.modules.ai.router import router as ai_router
from app.modules.bookings.router import router as bookings_router
from app.modules.catalogue.router import router as catalogue_router
from app.modules.clients.router import router as clients_router
from app.modules.identity.router import (
    coach_website_keys_router,
    public_router,
)
from app.modules.identity.router import router as identity_router
from app.modules.notifications.router import router as notifications_router
from app.modules.payments.router import router as payments_router

app = FastAPI(
    title="Falcoon API",
    version="0.1.0",
    description="Falcoon backend API",
)
app.add_middleware(RequestIdMiddleware)
app.include_router(health_router)
for router in (
    identity_router,
    coach_website_keys_router,
    public_router,
    catalogue_router,
    bookings_router,
    payments_router,
    notifications_router,
    clients_router,
    admin_router,
    ai_router,
):
    app.include_router(router, prefix="/v1")


@app.exception_handler(APIError)
async def handle_api_error(request: Request, exc: APIError) -> JSONResponse:
    error: dict[str, object] = {
        "code": exc.code,
        "message": exc.message,
        "request_id": request.state.request_id,
    }
    if exc.fields is not None:
        error["fields"] = exc.fields
    return JSONResponse(status_code=exc.status_code, content={"error": error})


@app.exception_handler(RequestValidationError)
async def handle_validation_error(
    request: Request,
    exc: RequestValidationError,
) -> JSONResponse:
    fields = {
        ".".join(str(part) for part in error["loc"] if part not in {"body", "query", "path"}): (
            error["msg"]
        )
        for error in exc.errors()
    }
    return JSONResponse(
        status_code=422,
        content={
            "error": {
                "code": "validation_failed",
                "message": "The request is invalid.",
                "request_id": request.state.request_id,
                "fields": fields,
            }
        },
    )
