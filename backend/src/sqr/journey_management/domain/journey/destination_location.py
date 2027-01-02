from dataclasses import dataclass
from enum import StrEnum

from sqr.journey_management.domain.exceptions import InvalidDestinationLocation


class OsmType(StrEnum):
    NODE = "NODE"
    WAY = "WAY"
    RELATION = "RELATION"


@dataclass(frozen=True)
class DestinationLocation:
    osm_id: int
    type: OsmType

    def __post_init__(self) -> None:
        if self.osm_id <= 0:
            raise InvalidDestinationLocation("OSM ID must be positive")
