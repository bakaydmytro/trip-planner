from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import date
from typing import Any, Dict, List, Optional


@dataclass
class UserPrefs:
    min_length_km: float
    max_length_km: float
    difficulty: Optional[str]
    trip_length_days: int
    search_from: date
    search_to: date
    seed: Optional[int] = None


@dataclass
class TripPlan:
    start_date: str
    end_date: str
    avg_temp: float
    avg_pop: float
    dominant_weather: str
    route_name: str
    route_link: Optional[str]
    route_length_km_candidates: List[float]
    route_difficulty_levels: List[str]
    distance_km: float
    difficulty: Optional[str]
    gear_types: List[str]

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)
