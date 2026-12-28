"""The permission vocabulary of a journey's members."""

from enum import StrEnum


class Permission(StrEnum):
    """What a member may do inside the journey."""

    READ = "read"
    WRITE = "write"
