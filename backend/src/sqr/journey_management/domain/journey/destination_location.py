from dataclasses import dataclass
from enum import StrEnum


class OsmType(StrEnum):
    NODE = "NODE"
    WAY = "WAY"
    RELATION = "RELATION"


@dataclass(frozen=True)
class DestinationLocation:
    osm_id: int
    type: OsmType
