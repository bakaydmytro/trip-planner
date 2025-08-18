from __future__ import annotations

import json

from agents.trip_agent import TripAgent
from config.config import GEAR_DATASET_PATH
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from models.schemas import TripRequest, TripResponse

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

trip_agent = TripAgent()


@app.post("/plan-trip", response_model=TripResponse)
async def plan_trip(req: TripRequest):
    try:
        plan = trip_agent.plan_trip(req)
        return TripResponse(reply=json.dumps(plan.to_dict(), ensure_ascii=False))
    except Exception as e:
        return TripResponse(reply=json.dumps({"error": str(e)}, ensure_ascii=False))


@app.get("/gear")
async def get_gear():
    try:
        with GEAR_DATASET_PATH.open("r", encoding="utf-8") as f:
            gear_data = json.load(f)
        gear_types = sorted(
            {
                str(item.get("type", "")).strip()
                for item in gear_data
                if item.get("type")
            }
        )
        return {"gear_types": gear_types}
    except Exception as e:
        return {"gear_types": [], "error": str(e)}


@app.get("/health")
async def health():
    return {"status": "ok"}
