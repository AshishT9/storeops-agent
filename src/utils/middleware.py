"""Give each request a correlation id, log its start and end, and contain crashes."""

import logging
import re
import time
import uuid

from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import Response

from src.utils.exceptions import error_response
from src.utils.logging import correlation_id_var

logger = logging.getLogger(__name__)
_SAFE_ID = re.compile(r"[\w.-]{1,64}")


class CorrelationIdMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        supplied = request.headers.get("X-Correlation-ID", "")
        correlation_id = supplied if _SAFE_ID.fullmatch(supplied) else str(uuid.uuid4())
        token = correlation_id_var.set(correlation_id)
        started = time.perf_counter()
        context = {"method": request.method, "path": request.url.path}
        logger.info("Request started", extra=context)
        try:
            try:
                response = await call_next(request)
            except Exception:
                logger.exception("Unhandled error", extra=context)
                response = error_response(500, "internal_error", "Internal server error.")
            duration_ms = round((time.perf_counter() - started) * 1000, 1)
            logger.info(
                "Request finished",
                extra={**context, "status": response.status_code, "duration_ms": duration_ms},
            )
        finally:
            correlation_id_var.reset(token)
        response.headers["X-Correlation-ID"] = correlation_id
        return response
