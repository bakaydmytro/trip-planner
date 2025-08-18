import json
import time
from pathlib import Path
from typing import List, Optional

from config.config import GEAR_DATASET_PATH
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from pydantic import BaseModel, Field


class RecommendedTypes(BaseModel):
    types: List[str] = Field(
        ..., description="Subset of allowed gear TYPE labels to bring for this trip."
    )


class GearAgent:

    def __init__(
        self,
        model: str = "gpt-4o-mini",
        temperature: float = 0.0,
        gear_json_path: Optional[str] = None,
    ):
        self.llm = ChatOpenAI(model=model, temperature=temperature)
        gear_path = Path(gear_json_path) if gear_json_path else GEAR_DATASET_PATH

        with gear_path.open("r", encoding="utf-8") as f:
            raw = json.load(f)

        seen = []
        for item in raw:
            t = (item.get("type") or "").strip()
            if t and t not in seen:
                seen.append(t)
        self.allowed_types = seen

        self.prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    "You are a hiking gear planner. "
                    "Respond using the provided JSON schema only.",
                ),
                (
                    "human",
                    "User current gear (free-text list): {user_gear}\n"
                    "Trip length (days): {trip_length_days}\n"
                    "Difficulty (user input): {difficulty_user}\n"
                    "Allowed gear TYPE labels (choose a subset; use only these):\n{allowed_types}\n\n"
                    "Rules:\n"
                    "- Return a subset of allowed TYPES that are advisable for this trip.\n"
                    "- Include safety basics if present among allowed TYPES (pack, water, rain/warm, lighting).\n"
                    "- If trip_length_days >= 2, include overnight-related TYPES if present (shelter/tent, sleeping, cooking, etc.).\n"
                    "- Harder difficulty may require more robust TYPES if present.\n"
                    "- Consider user_gear to avoid unnecessary TYPES when clearly covered, but prefer safety.\n",
                ),
            ]
        )

        self.structured_llm = self.llm.with_structured_output(RecommendedTypes)

    def _retry(self, fn, *args, retries: int = 2, base_delay: float = 0.5, **kwargs):
        attempt, delay = 0, base_delay
        while True:
            try:
                return fn(*args, **kwargs)
            except Exception:
                if attempt >= retries:
                    raise
                time.sleep(delay)
                delay *= 2
                attempt += 1

    def check_gear_types(
        self,
        user_gear: List[str],
        trip_length_days: int,
        difficulty: Optional[str],
    ) -> List[str]:

        chain = self.prompt | self.structured_llm
        result: RecommendedTypes = self._retry(
            chain.invoke,
            {
                "user_gear": json.dumps(user_gear, ensure_ascii=False),
                "trip_length_days": trip_length_days,
                "difficulty_user": difficulty or "",
                "allowed_types": json.dumps(self.allowed_types, ensure_ascii=False),
            },
        )

        allowed = set(self.allowed_types)
        out, seen = [], set()
        for t in result.types:
            t = str(t)
            if t in allowed and t not in seen:
                out.append(t)
                seen.add(t)
        return out
