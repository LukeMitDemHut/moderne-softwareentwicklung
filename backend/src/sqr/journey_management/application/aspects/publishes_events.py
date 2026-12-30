"""Aspect: publish the domain events an event-bearing result collected."""

from collections.abc import Callable
from functools import wraps
from typing import ParamSpec, Protocol, TypeVar, cast

from sqr.journey_management.application.ports import EventPublisher
from sqr.journey_management.domain.journey.events.domain_event import DomainEvent

P = ParamSpec("P")
R = TypeVar("R")


class _EventSource(Protocol):
    def pull_events(self) -> list[DomainEvent]: ...


class _PublishingHandler(Protocol):
    publisher: EventPublisher


def publishes_events[**P, R](func: Callable[P, R]) -> Callable[P, R]:
    """Publishes the events pulled from the result after a successful call."""

    @wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        result = func(*args, **kwargs)
        handler = cast(_PublishingHandler, args[0])
        source = cast(_EventSource, result)
        for event in source.pull_events():
            handler.publisher.publish(event)
        return result

    return wrapper
