from dataclasses import dataclass

from sqr.journey_management.domain.exceptions import InvalidActivityLocation
from sqr.journey_management.domain.journey.destination_location import OsmType


@dataclass(frozen=True)
class ActivityLocation:
    osm_id: int
    type: OsmType

    def __post_init__(self) -> None:
        if self.osm_id <= 0:
            raise InvalidActivityLocation("OSM ID must be positive")
