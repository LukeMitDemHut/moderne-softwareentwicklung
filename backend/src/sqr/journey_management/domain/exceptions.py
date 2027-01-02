class DomainError(Exception):
    """Base class for all rule violations in the domain layer."""


class InvalidJourneyTimeframe(DomainError):
    """Raised when the start and end date of a journey are not valid."""


class InvalidJourneyTitle(DomainError):
    """Title of the journey is invalid."""


class JourneyNotFound(DomainError):
    """Raised when a journey with the specified identity cannot be found."""


class CompanionNotFound(DomainError):
    """Raised when a companion operation targets a user who is not a journey member."""


class UserAlreadyCompanion(DomainError):
    """Raised when a user is added to a journey they already belong to."""


class OwnerCannotBeRemoved(DomainError):
    """Raised when removing the owner companion — a journey always keeps its owner."""


class InvalidDestinationLocation(DomainError):
    """Raised when the location of a destination is not valid."""


class InvalidActivityLocation(DomainError):
    """Raised when the location of an activity is not valid."""


class InvalidActivityName(DomainError):
    """Name of the activity is invalid."""


class InvalidActivityDescription(DomainError):
    """Description of the activity is invalid."""


class InvalidActivityTimeframe(DomainError):
    """Raised when the timeframe of an activity is not valid."""


class InvalidDestinationName(DomainError):
    """Name of the destination is invalid."""


class InvalidDestinationTimeframe(DomainError):
    """Raised when the timeframe of a destination is not valid."""


class DestinationNotFound(DomainError):
    """Raised when an activity targets a destination not in the journey."""


class ActivityNotFound(DomainError):
    """Raised when an operation targets an activity not in the journey."""
