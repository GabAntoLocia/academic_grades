"""
Shared domain exceptions.
Each bounded context raises these; the API layer maps them to HTTP responses.
"""


class DomainException(Exception):
    """Base for all domain-level errors."""


class EntityNotFound(DomainException):
    def __init__(self, entity: str, entity_id: str):
        super().__init__(f"{entity} '{entity_id}' not found.")


class DuplicateEntity(DomainException):
    def __init__(self, entity: str, field: str, value: str):
        super().__init__(f"{entity} with {field}='{value}' already exists.")


class UnauthorizedAction(DomainException):
    def __init__(self, action: str):
        super().__init__(f"Unauthorized to perform '{action}'.")


class InvalidValue(DomainException):
    """Raised when a value object receives an invalid value."""
