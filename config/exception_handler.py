"""
Maps domain exceptions to HTTP responses.
Keeps the API layer clean — no try/except in views.
"""
from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status

from src.shared.exceptions import (
    EntityNotFound,
    DuplicateEntity,
    UnauthorizedAction,
    InvalidValue,
    DomainException,
)

_DOMAIN_STATUS_MAP = {
    EntityNotFound: status.HTTP_404_NOT_FOUND,
    DuplicateEntity: status.HTTP_409_CONFLICT,
    UnauthorizedAction: status.HTTP_403_FORBIDDEN,
    InvalidValue: status.HTTP_422_UNPROCESSABLE_ENTITY,
    DomainException: status.HTTP_400_BAD_REQUEST,
}


def domain_exception_handler(exc, context):
    for exc_class, http_status in _DOMAIN_STATUS_MAP.items():
        if isinstance(exc, exc_class):
            return Response({"error": str(exc)}, status=http_status)
    # Fall back to DRF default
    return exception_handler(exc, context)
