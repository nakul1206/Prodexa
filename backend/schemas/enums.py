from enum import Enum


class AttributeStatus(str, Enum):
    """Allowed status values for an attribute."""
    VERIFIED = "verified"
    INFERRED = "inferred"
    REVIEW = "review"
    CONFLICT = "conflict"
    MISSING = "missing"
