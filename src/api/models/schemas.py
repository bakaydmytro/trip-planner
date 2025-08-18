from typing import List, Optional

from pydantic import BaseModel


class TripPreferences(BaseModel):
    start_date: str
    end_date: str
    distance_min: float
    distance_max: float
    difficulty: str
    age: int
    selected_gear: List[str]
    other_gear: Optional[str] = None
    trip_length_days: int


class TripRequest(BaseModel):
    message: str
    preferences: TripPreferences


class TripResponse(BaseModel):
    reply: str
