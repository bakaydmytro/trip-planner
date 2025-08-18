from datetime import date
from typing import List, Optional, Tuple

from models.models import UserPrefs
from models.schemas import TripRequest

DIFFICULTY_MAP = {
    "easy": "baja",
    "moderate": "media",
    "hard": "alta",
}


def map_difficulty(user_diff: Optional[str]) -> Optional[str]:
    if not user_diff:
        return None
    s = user_diff.lower().strip()
    return DIFFICULTY_MAP.get(s, s)


def _merge_user_gear(selected: List[str], other: str | None) -> List[str]:
    items = [s for s in (selected or []) if s]
    if other:
        extra = [x.strip() for x in other.replace(";", ",").split(",") if x.strip()]
        items.extend(extra)
    seen, out = set(), []
    for x in items:
        if x.lower() not in seen:
            out.append(x)
            seen.add(x.lower())
    return out


def map_trip_request(req: TripRequest) -> Tuple[UserPrefs, List[str]]:
    prefs = req.preferences

    search_from = date.fromisoformat(prefs.start_date)
    search_to = date.fromisoformat(prefs.end_date)

    user_prefs = UserPrefs(
        min_length_km=prefs.distance_min,
        max_length_km=prefs.distance_max,
        difficulty=prefs.difficulty,
        trip_length_days=prefs.trip_length_days,
        search_from=search_from,
        search_to=search_to,
        seed=None,
    )

    user_gear = _merge_user_gear(prefs.selected_gear, prefs.other_gear)

    return user_prefs, user_gear
