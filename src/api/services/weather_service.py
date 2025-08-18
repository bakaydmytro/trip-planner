from collections import Counter, defaultdict
from datetime import date, datetime

import requests
from config.config import OPEN_WEATHER_API_KEY


class WeatherService:
    def __init__(self, lat: float = 43.1846, lon: float = -4.8281):
        self.api_key = OPEN_WEATHER_API_KEY or ""
        if not self.api_key:
            raise ValueError("OpenWeather API key not found in environment variables")
        self.lat = lat
        self.lon = lon

    def get_forecast(self, start_date: date, end_date: date):
        url = "https://api.openweathermap.org/data/2.5/forecast"
        params = {
            "lat": self.lat,
            "lon": self.lon,
            "units": "metric",
            "appid": self.api_key,
        }

        print(f"[LOG] Requesting forecast: {url} with params={params}")
        resp = requests.get(url, params=params)
        print(f"[LOG] Status code: {resp.status_code}")
        resp.raise_for_status()

        data = resp.json()
        print(f"[LOG] Response keys: {list(data.keys())}")
        print(f"[LOG] Forecast entries total: {len(data.get('list', []))}")

        raw_entries = []
        for entry in data.get("list", []):
            dt = datetime.utcfromtimestamp(entry["dt"]).date()
            if start_date <= dt <= end_date:
                raw_entries.append(
                    {
                        "date": str(dt),
                        "temp": entry["main"]["temp"],
                        "weather": entry["weather"][0]["description"],
                        "pop": entry.get("pop", 0),
                    }
                )

        print(
            f"[LOG] Filtered forecasts between {start_date} and {end_date}: {len(raw_entries)}"
        )

        daily = defaultdict(list)
        for e in raw_entries:
            daily[e["date"]].append(e)

        aggregated = []
        for day, entries in daily.items():
            temps = [e["temp"] for e in entries]
            pops = [e["pop"] for e in entries]
            weathers = [e["weather"] for e in entries]

            aggregated.append(
                {
                    "date": day,
                    "temp_min": min(temps),
                    "temp_max": max(temps),
                    "temp_avg": round(sum(temps) / len(temps), 1),
                    "weather": Counter(weathers).most_common(1)[0][0],
                    "pop_max": max(pops),
                }
            )

        print(f"[LOG] Aggregated daily forecasts count: {len(aggregated)}")
        for a in aggregated:
            print(f"   [DAY] {a}")

        return aggregated

    def find_best_days(self, daily_forecasts, trip_length: int):
        print(
            f"[LOG] Finding best days for trip_length={trip_length}, forecasts_available={len(daily_forecasts)}"
        )
        if len(daily_forecasts) < trip_length:
            print("[LOG] Not enough days in forecast for requested trip length")
            return None

        def score(day):
            temp_score = -abs(day["temp_avg"] - 20)
            rain_penalty = -5 if day["pop_max"] > 0.3 else 0
            weather_bonus = (
                2
                if "clear" in day["weather"]
                else 1 if "clouds" in day["weather"] else 0
            )
            return temp_score + rain_penalty + weather_bonus

        scores = [score(d) for d in daily_forecasts]
        print(
            f"[LOG] Scores per day: {list(zip([d['date'] for d in daily_forecasts], scores))}"
        )

        best_sum = None
        best_range = (0, trip_length - 1)

        for i in range(len(scores) - trip_length + 1):
            window_sum = sum(scores[i : i + trip_length])
            print(f"[LOG] Window {i}-{i+trip_length-1} sum={window_sum}")
            if best_sum is None or window_sum > best_sum:
                best_sum = window_sum
                best_range = (i, i + trip_length - 1)

        trip_days = daily_forecasts[best_range[0] : best_range[1] + 1]

        avg_temp = round(sum(d["temp_avg"] for d in trip_days) / len(trip_days), 1)
        avg_pop = round(sum(d["pop_max"] for d in trip_days) / len(trip_days), 2)
        dominant_weather = Counter(d["weather"] for d in trip_days).most_common(1)[0][0]

        result = {
            "start_date": trip_days[0]["date"],
            "end_date": trip_days[-1]["date"],
            "avg_temp": avg_temp,
            "avg_pop": avg_pop,
            "dominant_weather": dominant_weather,
        }

        print(f"[LOG] Best trip found: {result}")
        return result

    def find_trip_dates_by_length(
        self, start_date: date, end_date: date, trip_length: int
    ):
        print(
            f"[LOG] find_trip_dates_by_length called with start={start_date}, end={end_date}, length={trip_length}"
        )
        forecasts = self.get_forecast(start_date, end_date)
        return self.find_best_days(forecasts, trip_length)
