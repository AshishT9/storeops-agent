"""Domain errors and the handler that turns them into one response shape."""

import logging
from http import HTTPStatus

from fastapi import Request
from fastapi.responses import JSONResponse

from src.schemas.error_schema import ErrorResponse
from src.utils.logging import correlation_id_var

logger = logging.getLogger(__name__)


class ServiceError(Exception):
    status_code = HTTPStatus.INTERNAL_SERVER_ERROR
    code = "internal_error"

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


class NotFoundError(ServiceError):
    status_code, code = HTTPStatus.NOT_FOUND, "not_found"


class ConflictError(ServiceError):
    status_code, code = HTTPStatus.CONFLICT, "conflict"


class AuthenticationError(ServiceError):
    status_code, code = HTTPStatus.UNAUTHORIZED, "unauthenticated"


class UpstreamServiceError(ServiceError):
    status_code, code = HTTPStatus.BAD_GATEWAY, "upstream_error"


class ConfigError(ServiceError):
    code = "config_error"


def error_response(status_code: int, code: str, message: str) -> JSONResponse:
    body = ErrorResponse(code=code, message=message, correlation_id=correlation_id_var.get())
    return JSONResponse(status_code=status_code, content=body.model_dump())


async def service_error_handler(request: Request, exc: Exception) -> JSONResponse:
    if not isinstance(exc, ServiceError):
        raise exc
    logger.warning("Request failed", extra={"code": exc.code, "path": request.url.path})
    return error_response(exc.status_code, exc.code, exc.message)
