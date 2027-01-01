from dataclasses import dataclass

from sqr.journey_management.domain.journey.destination_location import OsmType


@dataclass(frozen=True)
class ActivityLocation:
    osm_id: int
    type: OsmType
