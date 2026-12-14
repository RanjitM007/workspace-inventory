"""Shared, case-insensitive user matching."""

from typing import Optional


def normalize_user(user: Optional[str]) -> Optional[str]:
    """Return a trimmed, case-insensitive filter, or None for blank input."""
    if user is None:
        return None
    return user.strip().lower() or None


def matches_user(user: Optional[str], *values: Optional[str]) -> bool:
    """Match a user against any value using case-insensitive substrings."""
    needle = normalize_user(user)
    return needle is None or any(
        needle in value.lower() for value in values if value
    )
