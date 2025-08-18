import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()


def get_env_var(name: str, required: bool = True) -> str | None:
    value = os.getenv(name)
    if not value:
        msg = f"[WARN] Environment variable {name} is not set or empty"
        print(msg)
        if required:
            raise ValueError(msg)
        return None
    return value


OPEN_WEATHER_API_KEY = get_env_var("OPEN_WEATHER_API_KEY")
OPEN_WEATHER_API_URL = get_env_var("OPEN_WEATHER_API_URL")
OPENAI_API_KEY = get_env_var("OPENAI_API_KEY")

ROUTES_DATASET_PATH = Path(__file__).parent / "../data/picos_itineraries_full.json"
GEAR_DATASET_PATH = Path(__file__).parent / "../data/gear_list.json"
