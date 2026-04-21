# middleware/permission_logging.py
from typing import Optional

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
import logging


logger = logging.getLogger(__name__)


class PermissionLoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        response = await call_next(request)

        # Log des accès refusés
        if response.status_code == 403:
            user = getattr(request.state, "user", None)
            logger.warning(
                f"Access denied - User: {user.id if user else 'anonymous'} - "
                f"Path: {request.url.path} - Method: {request.method}"
            )

        return response

