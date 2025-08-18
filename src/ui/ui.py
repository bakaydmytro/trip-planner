import json
import os
from datetime import date, timedelta

import requests
import streamlit as st

st.set_page_config(page_title="Trip Planner", layout="wide")

API_URL = os.getenv("REACT_APP_API_URL", "http://api:8000")


def render_trip(data: dict) -> None:
    st.subheader("🌤️ Trip Summary")
    st.write(f"**Dates:** {data.get('start_date','?')} → {data.get('end_date','?')}")
    if "avg_temp" in data:
        st.write(f"**Average temperature:** {data['avg_temp']} °C")
    if "avg_pop" in data:
        try:
            pop_pct = round(float(data["avg_pop"]) * 100)
            st.write(f"**Rain probability (max):** {pop_pct}%")
        except Exception:
            st.write(f"**Rain probability (max):** {data['avg_pop']}")
    if "dominant_weather" in data:
        st.write(f"**Weather:** {data['dominant_weather']}")

    st.subheader("🗺️ Route")
    route_name = data.get("route_name", "Unknown route")
    route_link = data.get("route_link")
    if route_link:
        st.markdown(f"[{route_name}]({route_link})")
    else:
        st.write(route_name)

    if "route_length_km_candidates" in data:
        try:
            opts = ", ".join(str(x) for x in data["route_length_km_candidates"])
            st.write(f"**Distance options:** {opts} km")
        except Exception:
            pass
    if "distance_km" in data:
        st.write(f"**Primary distance:** {data['distance_km']} km")
    if "difficulty" in data:
        st.write(f"**Difficulty:** {data['difficulty']}")

    st.subheader("🎒 Suggested Gear Types")
    if isinstance(data.get("gear_types"), list) and data["gear_types"]:
        st.write(", ".join(str(x) for x in data["gear_types"]))
    else:
        st.write("No gear suggestions available.")


with st.sidebar:
    st.header("Preferences")

    today = date.today()
    start = st.date_input("Start date (window start)", today + timedelta(days=2))
    end = st.date_input("End date (window end)", today + timedelta(days=9))
    if end < start:
        st.error("End date must be on/after start date.")

    trip_length_days = st.number_input(
        "Trip length (days)", min_value=1, max_value=14, value=2, step=1
    )

    distance_min, distance_max = st.slider(
        "Distance range (km)", 1.0, 50.0, (5.0, 10.0), step=0.5
    )

    difficulty = st.selectbox("Trip difficulty", ["easy", "moderate", "hard"], index=1)
    age = st.number_input("Your age", min_value=12, max_value=100, value=30)

    st.subheader("Available gear")
    try:
        resp = requests.get(f"{API_URL}/gear", timeout=10)
        gear_types = (
            resp.json().get("gear_types", []) if resp.status_code == 200 else []
        )
    except Exception:
        gear_types = []

    selected_gear = st.multiselect("Select gear you already have:", sorted(gear_types))
    other_gear = st.text_area("Other gear (optional)")

st.title("Trip Planner")

user_msg = st.chat_input("Type your message...")
if user_msg:
    st.chat_message("user").write(user_msg)

    payload = {
        "message": user_msg,
        "preferences": {
            "start_date": str(start),
            "end_date": str(end),
            "trip_length_days": int(trip_length_days),
            "distance_min": float(distance_min),
            "distance_max": float(distance_max),
            "difficulty": difficulty,
            "age": int(age),
            "selected_gear": selected_gear,
            "other_gear": other_gear,
        },
    }

    assistant_msg_data = None
    assistant_msg_text = None

    with st.spinner("Planning your trip..."):
        try:
            resp = requests.post(f"{API_URL}/plan-trip", json=payload, timeout=30)
            if resp.status_code == 200:
                reply = resp.json().get("reply")
                if isinstance(reply, dict):
                    assistant_msg_data = reply
                elif isinstance(reply, str):
                    try:
                        assistant_msg_data = json.loads(reply)
                    except Exception:
                        assistant_msg_text = reply
                else:
                    assistant_msg_text = "Unexpected response format."
            else:
                assistant_msg_text = f"HTTP {resp.status_code}: {resp.text}"
        except Exception as e:
            assistant_msg_text = f"Request failed: {e}"

    if (
        assistant_msg_data
        and isinstance(assistant_msg_data, dict)
        and "start_date" in assistant_msg_data
    ):
        render_trip(assistant_msg_data)
        with st.expander("Raw response"):
            st.json(assistant_msg_data)
    elif assistant_msg_data:
        st.chat_message("assistant").json(assistant_msg_data)
    else:
        st.chat_message("assistant").write(assistant_msg_text or "No reply")
