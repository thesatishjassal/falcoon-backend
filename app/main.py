from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.api.routes.health import router as health_router
from app.core.errors import APIError
from app.core.request_context import RequestIdMiddleware

app = FastAPI(
    title="Falcoon API",
    version="0.1.0",
    description="Falcoon backend API",
)
app.add_middleware(RequestIdMiddleware)
app.include_router(health_router)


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
