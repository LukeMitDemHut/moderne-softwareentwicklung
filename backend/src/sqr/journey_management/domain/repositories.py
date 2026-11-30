"""Repository ports: the promises the application may count on by type.

Implementations (adapters) live outward in the infrastructure layer.
"""

from abc import ABC, abstractmethod
from uuid import UUID

from sqr.journey_management.domain.journey.journey import Journey
from sqr.journey_management.domain.exceptions import JourneyNotFound


class JourneyRepository(ABC):
    """Repository interface for managing Journey aggregates."""

    @abstractmethod
    def save(self, journey: Journey) -> None:
        """Store the aggregate's current state, keyed by its identity."""

    @abstractmethod
    def find_by_id(self, journey_id: UUID) -> Journey:
        """Find a journey by its identity.

        Args:
            journey_id: The identity of the journey to find.

        Returns:
            The journey with the given identity.

        Raises:
            JourneyNotFound: If no journey with this identity exists.
        """ith this identity, or raise JourneyNotFound if unknown."""

