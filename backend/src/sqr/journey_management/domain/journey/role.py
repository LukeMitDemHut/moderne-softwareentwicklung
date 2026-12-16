"""The role vocabulary of a journey's members."""

from enum import StrEnum


class Role(StrEnum):
    """A member's standing within the journey."""

    OWNER = "OWNER"
    COMPANION = "COMPANION"
