# CivicAI — AI-powered Hyperlocal Community Problem Solver

Built for Coding Ninjas × Google for Developers — Vibe2Ship Hackathon.

## Project Structure

```
civicai/
  backend/      FastAPI + Gemini agent pipeline + Firestore
  frontend/     React (Vite) + TypeScript + Tailwind + shadcn/ui
  firestore.rules
  firestore.indexes.json
  firebase.json
  storage.rules
  docker-compose.yml
  cloudbuild.yaml
```

## Prerequisites

- Node.js 20+
- Python 3.12+
- A Firebase project (Firestore, Auth, Storage enabled)
- A Gemini API key (Google AI Studio or Vertex AI)
- Firebase CLI (`npm install -g firebase-tools`)
- Docker (for containerized deploy)

## Backend Setup

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.template .env   # fill in real values
# Place your Firebase service account JSON at the path referenced in .env
uvicorn app.main:app --reload --port 8080
```

API docs available at `http://localhost:8080/docs`.

### Seed demo data

```bash
cd backend
python seed_demo.py
```

## Frontend Setup

```bash
cd frontend
npm install
cp .env.template .env.local   # fill in real values
npm run dev
```

App available at `http://localhost:5173`.

## Full Stack via Docker Compose

```bash
docker compose up --build
```

## Deploy

```bash
# Backend → Cloud Run (via Cloud Build)
gcloud builds submit --config cloudbuild.yaml

# Frontend → Firebase Hosting
cd frontend && npm run build && cd ..
firebase deploy --only hosting

# Firestore rules/indexes
firebase deploy --only firestore:rules,firestore:indexes,storage
```

## Architecture

See the architecture document for full product/system design — AI agent pipeline,
Firestore schema, API contracts, and deployment topology.

## Current Milestone Status

**Milestone 1 (this scaffold): COMPLETE**
- Full repository structure
- FastAPI backend with routers, services, and the full Gemini agent pipeline wired
- React frontend with routing, auth/theme providers, app shell, and page stubs
- Firebase configuration (Auth, Firestore rules/indexes, Storage rules)
- Docker + Cloud Build deployment configs
- Environment variable templates
- `seed_demo.py` for realistic demo data

**Next milestone:** feature-by-feature build-out starting with the report-creation
flow end-to-end (upload → AI pipeline → duplicate detection → issue detail view),
since that's the demo-critical path.
