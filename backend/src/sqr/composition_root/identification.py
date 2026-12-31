"""Resolution of the acting user."""

# TODO: This is a stub implementation of the identity resolution until we can track users identity and auenticate them
from uuid import UUID

from fastapi import Request

NIL_USER_ID = (
    "00000000-0000-0000-0000-000000000000"  # a caller without the identity header
)
ACTOR_HEADER = "x-actor-id"


def current_actor_from_header(request: Request) -> UUID:
    """Resolves the acting user from the caller's identity header."""
    return UUID(request.headers.get(ACTOR_HEADER, NIL_USER_ID))
