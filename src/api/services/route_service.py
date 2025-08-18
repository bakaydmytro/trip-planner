import json
import re
from pathlib import Path
from typing import Dict, List, Optional

from config.config import ROUTES_DATASET_PATH
from mapper.trip_mapper import map_difficulty


class RouteService:
    def __init__(
        self, routes: Optional[List[Dict]] = None, json_path: Optional[str] = None
    ):
        if routes is not None:
            self.routes = routes
        else:
            path = Path(json_path) if json_path else ROUTES_DATASET_PATH
            with path.open("r", encoding="utf-8") as f:
                self.routes = json.load(f)

    def parse_length(self, length_str: str):
        if not length_str:
            return []

        parts = length_str.split(";")
        values = []
        for p in parts:
            matches = re.findall(r"[\d,.]+", p)
            for m in matches:
                cleaned = m.replace(",", ".")
                try:
                    values.append(float(cleaned))
                except ValueError:
                    print(f"[LOG] Skipping unparsable length part: {m}")
        return values

    def normalize_difficulty(self, diff_str: Optional[str]) -> List[str]:
        if not diff_str:
            return []
        s = diff_str.lower()
        levels = []
        if "baja" in s:
            levels.append("baja")
        if "media" in s:
            levels.append("media")
        if "alta" in s:
            levels.append("alta")
        return levels

    def find_route(
        self, min_length: float, max_length: float, difficulty: Optional[str] = None
    ) -> Optional[Dict]:
        target_diff = map_difficulty(difficulty)
        for route in self.routes:
            lengths = self.parse_length(route.get("length", "0"))
            diffs = self.normalize_difficulty(route.get("difficulty"))
            if any(min_length <= l <= max_length for l in lengths):
                if not target_diff or target_diff in diffs:
                    return route
        return None
