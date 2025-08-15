# Smart Mobility Orchestrator

An AI-ready project you can push to GitHub. It simulates **real-time traffic ingestion**, recommends **parking & mode shift** (e.g., Uber Moto / bike, metro), and supports a **valet driver** feature that parks your car back at home. Designed with clean boundaries so you can later hook in real APIs (HERE, TomTom, Google, OpenStreetMap Overpass, Metro GTFS, ride-hailing).

> ⚠️ This project **does not control real traffic lights**. It provides decision APIs and a webhook layer intended for integration with city traffic controllers or IoT devices. The included logic is a safe simulation & recommendation system.

---

## Features

- **Traffic feed ingestion (mock + pluggable)** via `services/traffic.py` with adapters for HERE/TomTom in TODOs.
- **Parking suggestions** using proximity + availability heuristics (`services/parking.py`).
- **Mode-shift recommender** to suggest dropping car in a nearby lot and switch to Uber Moto/bike or Metro when congestion is high (`services/routing.py`).
- **Valet driver** request flow with status tracking (`services/valet.py`).
- **Background refresh** task to simulate real-time updates.
- **OpenAPI** docs at `/docs` and `/redoc`.
- **Leaflet demo UI** (no build step) at `/` that calls the backend.
- **SQLite** for local state, easily swappable for Postgres.
- **Docker** & **pytest** included.

---

## Quickstart

### 1) Local (Python 3.10+)

```bash
cd backend
python -m venv .venv && source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Create env
cp .env.example .env

# Run API
uvicorn app.main:app --reload
```

Open: http://127.0.0.1:8000/docs

### 2) Docker

```bash
docker compose up --build
```

Open: http://127.0.0.1:8000

---

## Environment

Copy `.env.example` to `.env` and fill if you later add real providers:

```
APP_ENV=dev
DATABASE_URL=sqlite:///./mobility.sqlite3

# Example placeholders for future provider integrations
HERE_API_KEY=
TOMTOM_API_KEY=
MAPBOX_TOKEN=
UBER_SERVER_TOKEN=
METRO_GTFS_URL=
```

---

## API Overview

- `GET /health` – liveness check
- `GET /traffic/snapshot?lat=..&lng=..&radius_km=..` – latest traffic snapshot
- `GET /parking/nearby?lat=..&lng=..` – parking recommendations
- `POST /plan` – give origin/destination; receive best plan (car-only vs park+ride);
- `POST /valet/request` – request a valet driver to return your car home
- `GET /valet/status/{request_id}` – check valet status
- `POST /control/signal-plan` – (simulated) recommend adaptive signal timing / corridor priorities

See `/docs` for schemas.

---

## Folder Structure

```
smart-mobility-orchestrator/
├── backend/
│   ├── app/
│   │   ├── main.py           # FastAPI entry, routes
│   │   ├── config.py         # Env handling
│   │   ├── db.py             # SQLAlchemy session
│   │   ├── models.py         # ORM models
│   │   ├── schemas.py        # Pydantic schemas
│   │   ├── deps.py           # DI helpers
│   │   ├── tasks.py          # background refresh (mock "real-time")
│   │   └── services/
│   │       ├── traffic.py
│   │       ├── parking.py
│   │       ├── routing.py
│   │       └── valet.py
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   └── static/index.html     # Leaflet demo UI using API
├── docker/
│   ├── Dockerfile
│   └── docker-compose.yml
├── tests/
│   ├── test_health.py
│   └── test_plan.py
└── README.md
```

---

## How "Control" Works (Simulated)

- The `/control/signal-plan` endpoint computes **recommended** offsets/phase splits for a corridor based on congestion levels and queue estimates. In a real deployment, a traffic controller would consume this output via webhook/SDK to set signals.
- The current logic is a simple proportional allocator; swap it with your adaptive strategy or RL agent later.

---

## Next Steps / TODO

- Replace mock traffic with HERE/TomTom/Google Roads live APIs.
- Hook parking availability to an operator feed or Overpass/OSM.
- Integrate GTFS and real metro station data.
- Add Uber/Mobility partner integration for quotes and ETAs.
- Add auth & rate limiting.
- Add simulation notebook & RL-based signal control.
