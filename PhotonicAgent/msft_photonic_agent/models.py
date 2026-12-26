import math
from dataclasses import dataclass

@dataclass(frozen=True)
class Link:
    length_m: float
    group_index: float
    attenuation_db_km: float
    lanes: int
    lane_bps: float

    def __post_init__(self):
        if not all(math.isfinite(x) for x in (self.length_m, self.group_index, self.attenuation_db_km, self.lane_bps)):
            raise ValueError("Link parameters must be finite")
        if self.length_m < 0 or self.group_index < 1 or self.attenuation_db_km < 0:
            raise ValueError("Invalid length, group index, or attenuation")
        if type(self.lanes) is not int or self.lanes <= 0 or self.lane_bps <= 0:
            raise ValueError("Lane count and bit rate must be positive")
