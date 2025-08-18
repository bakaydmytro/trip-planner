from __future__ import annotations

import random

from agents.gear_agent import GearAgent
from mapper.trip_mapper import map_trip_request
from models.models import TripPlan
from models.schemas import TripRequest
from services.route_service import RouteService
from services.weather_service import WeatherService


class TripAgent:
    def __init__(self):
        self.routes = RouteService()
        self.weather = WeatherService()
        self.gear = GearAgent()

    def plan_trip(self, request: TripRequest) -> TripPlan:

        prefs, user_gear = map_trip_request(request)

        if prefs.seed is not None:
            random.seed(prefs.seed)

        best = self.weather.find_trip_dates_by_length(
            prefs.search_from,
            prefs.search_to,
            prefs.trip_length_days,
        )
        if not best:
            raise RuntimeError("No suitable dates found in weather forecast.")

        route_obj = self.routes.find_route(
            min_length=prefs.min_length_km,
            max_length=prefs.max_length_km,
            difficulty=prefs.difficulty,
        )
        if not route_obj:
            raise RuntimeError("No matching route found for given preferences.")

        lengths = self.routes.parse_length(route_obj.get("length", "0"))
        diffs = self.routes.normalize_difficulty(route_obj.get("difficulty"))
        primary_distance = min(lengths) if lengths else 0.0

        gear_types = self.gear.check_gear_types(
            user_gear=user_gear,
            trip_length_days=prefs.trip_length_days,
            difficulty=prefs.difficulty,
        )

        return TripPlan(
            start_date=best["start_date"],
            end_date=best["end_date"],
            avg_temp=best["avg_temp"],
            avg_pop=best["avg_pop"],
            dominant_weather=best["dominant_weather"],
            route_name=route_obj.get("name"),
            route_link=route_obj.get("link"),
            route_length_km_candidates=lengths,
            route_difficulty_levels=diffs,
            distance_km=primary_distance,
            difficulty=prefs.difficulty,
            gear_types=gear_types,
        )
