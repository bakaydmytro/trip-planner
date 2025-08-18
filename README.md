# Trip Planner

Plan hiking trips based on weather, routes, and required gear.


### Environment Variables

Create a `.env` file inside `src/api/`:

```env
OPEN_WEATHER_API_KEY=your_openweather_key
OPEN_WEATHER_API_URL=your_openweather_api_url
OPENAI_API_KEY=your_openai_key
```

---

## Project Structure

```
src/
  api/                # FastAPI backend
    api.py            # Main API entry
    agents/           # Agents for trip & gear logic
    models/           # Pydantic schemas and dataclasses
    services/         # Weather + route services
  ui/                 # Streamlit frontend
    ui.py             # Main UI entry
docker-compose.yml    # Orchestration for API + UI
```

---

## Run with Docker (recommended)

```bash
docker compose up --build
```

* API → [http://localhost:8000](http://localhost:8000)
* UI → [http://localhost:8501](http://localhost:8501)

---

## Run Locally

### 1. Backend (API)

```bash
cd src/api
pip install -r requirements.txt
uvicorn api:app --reload --port 8000
```

### 2. Frontend (UI)

```bash
cd src/ui
pip install -r requirements.txt
streamlit run ui.py --server.port 8501
```
