from fastapi import FastAPI

from app.domain.errors import AppError
from fastapi.exceptions import RequestValidationError

from app.presentation.error_handlers import (
    app_error_handler,
    request_validation_error_handler,
    unhandled_exception_handler,
)
from app.presentation.routers import buildings as buildings_router
from app.presentation.routers import organizations as organizations_router


def create_app() -> FastAPI:
    app = FastAPI(
        title="Org Directory API",
        version="0.1.0",
        docs_url="/docs",
        redoc_url=None,
    )

    app.add_exception_handler(AppError, app_error_handler)
    app.add_exception_handler(RequestValidationError, request_validation_error_handler)
    app.add_exception_handler(Exception, unhandled_exception_handler)

    app.include_router(buildings_router.router)
    app.include_router(organizations_router.router)

    return app

