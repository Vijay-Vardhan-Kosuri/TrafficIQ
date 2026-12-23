# TrafficIQ – Intelligent Traffic Management System

TrafficIQ is a full-stack, production-oriented intelligent traffic monitoring, computer vision analytics, machine learning prediction, and human-in-the-loop signal optimization platform.

## Architecture Overview

- **Frontend (`frontend/`)**: React 18, TypeScript, Vite, TanStack Query, Zustand, React Router, Axios, Recharts, Leaflet (OpenStreetMap), WebSockets.
- **Backend (`backend/`)**: Django 5, Django REST Framework, SimpleJWT, Django Channels (ASGI/WebSockets), Celery, drf-spectacular (OpenAPI/Swagger), ReportLab (PDF), OpenPyXL (Excel).
- **AI & Computer Vision (`ai_engine/`)**: OpenCV (`cv2`), Ultralytics YOLO (with deterministic OpenCV MOG2/Contour fallback), Centroid+IoU multi-frame vehicle tracker, configurable traffic density & congestion engines, Scikit-learn Random Forest traffic predictor, and constraint-bounded signal optimizer with simulation mode.
- **Database**: MySQL 8.0 in production/Docker (`DB_ENGINE=mysql`), with zero-friction SQLite support (`DB_ENGINE=sqlite`) for local development and CI.

---

## Local Host Quick Start

### 1. Backend Setup

```powershell
cd TrafficIQ
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
cd backend
..\.venv\Scripts\python.exe manage.py migrate
..\.venv\Scripts\python.exe manage.py seed_traffic_iq
..\.venv\Scripts\python.exe manage.py runserver 0.0.0.0:8000
```

> For WebSocket support via ASGI (`ws://127.0.0.1:8000/ws/traffic/`), you can run:
> `..\.venv\Scripts\daphne.exe -b 0.0.0.0 -p 8000 config.asgi:application`

### 2. Frontend Setup (in a second terminal)

```powershell
cd TrafficIQ\frontend
npm.cmd install
npm.cmd run dev
```

Open **http://localhost:5173** in your browser.

### 3. Demo Accounts (Seeded by `seed_traffic_iq`)

All seeded accounts use password `TrafficIQ@2026!`:

| Role | Email |
|---|---|
| Super Admin | `admin@traffic-iq.local` |
| Traffic Control Administrator | `zoneadmin@traffic-iq.local` |
| Traffic Operator | `operator@traffic-iq.local` |
| Traffic Analyst | `analyst@traffic-iq.local` |
| Maintenance Engineer | `engineer@traffic-iq.local` |
| City Authority / Read-Only Auditor | `auditor@traffic-iq.local` |

---

## Running Tests

### Backend & AI/ML Test Suite (`pytest`)
```powershell
cd TrafficIQ
.\.venv\Scripts\pytest.exe backend\tests ai_engine\tests --cov=backend/apps --cov=ai_engine
```

### Frontend Component Tests (`vitest`)
```powershell
cd TrafficIQ\frontend
npm.cmd test
```

### Linting & Build Validation
```powershell
# Backend
.\.venv\Scripts\ruff.exe check backend ai_engine

# Frontend
cd frontend
npm.cmd run lint
npm.cmd run build
```

---

## Docker Compose Deployment (MySQL + Redis + Celery + Backend + Frontend)

```bash
cp .env.example .env
docker compose up --build
```
