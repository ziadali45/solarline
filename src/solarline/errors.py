"""Typed domain errors with stable machine-readable codes.

Every refusal in Solarline is one of these. The CLI maps ``exit_code``
onto the process exit status: 2 for unusable input or environment,
1 for a well-formed request the domain answers negatively.
"""


class DomainError(Exception):
    """Base class carrying a stable ``code`` for scripts and tests."""

    exit_code = 2

    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code
        self.message = message


class InputError(DomainError):
    """The caller supplied something unusable (exit 2)."""

    exit_code = 2


class RefusalError(DomainError):
    """The request is well-formed but the domain refuses it (exit 1)."""

    exit_code = 1


class NotFoundError(RefusalError):
    """A referenced record does not exist (exit 1)."""


class ConflictError(RefusalError):
    """The request conflicts with current state (exit 1)."""


class PermissionDeniedError(RefusalError):
    """The actor lacks the permission the operation needs (exit 1)."""


def bad_value(field: str, detail: str) -> InputError:
    return InputError("bad_value", f"{field}: {detail}")


def missing_field(field: str) -> InputError:
    return InputError("missing_field", f"{field} is required")


def unknown_field(field: str) -> InputError:
    return InputError("unknown_field", f"unknown field: {field}")


def not_found(entity: str, record_id: str) -> NotFoundError:
    return NotFoundError("not_found", f"{entity} {record_id} does not exist")
