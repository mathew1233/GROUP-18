"""Shared validation helpers and custom exceptions (Milestones 2 and 5)."""
import re


class ClinicError(Exception):
    """Base class for every error raised by the clinic system."""


class ValidationError(ClinicError, ValueError):
    """Raised when supplied data is invalid (empty name, negative amount...)."""


class IllegalStateError(ClinicError):
    """Raised when an operation is not allowed in the object's current state."""


class OverpaymentError(ClinicError):
    """Raised when a payment would exceed the outstanding bill balance."""


# Ugandan mobile format: 07XXXXXXXX or +2567XXXXXXXX
_PHONE_PATTERN = re.compile(r"^(?:\+256|0)7\d{8}$")


def require_text(value, field):
    if not isinstance(value, str) or not value.strip():
        raise ValidationError(f"{field} must be a non-empty string.")
    return value.strip()


def require_positive_amount(value, field):
    """Money is held as whole UGX (int) to avoid floating-point errors."""
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValidationError(f"{field} must be a whole number of UGX.")
    if value <= 0:
        raise ValidationError(f"{field} must be greater than zero.")
    return value


def require_non_negative_int(value, field):
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ValidationError(f"{field} must be a non-negative whole number.")
    return value


def require_phone(value, field="phone"):
    value = require_text(value, field)
    if not _PHONE_PATTERN.match(value):
        raise ValidationError(f"{field} must look like 0772123456 or +256772123456.")
    return value
