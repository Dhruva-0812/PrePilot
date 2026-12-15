# PrepPilot — AI-Powered Personal Learning Platform

PrepPilot is a full-stack educational SaaS platform combining a structured Learning Management System (LMS), Daily AI Learning Engine, bilingual Python + C Topic Studio, GATE CS 2027 preparation, DSA interview track, AI/ML Lab, 38-project workspace (PrepPilot, GridSense, and 36 mini-projects), real-data Analytics, and a drag-and-drop Learning Calendar.

## Architecture

- **Frontend (`frontend/`)**: React 18, TypeScript, Vite, Tailwind CSS (Midnight Aurora dark-first + optional light mode), Framer Motion, React Three Fiber / Three.js, Recharts, Lucide React.
- **Backend (`backend/`)**: Python FastAPI, SQLAlchemy 2.0, Pydantic v2, JWT + bcrypt authentication, `google-genai` Gemini backend integration (never exposed to frontend).
- **Database**: PostgreSQL-ready via `DATABASE_URL` (see `docker-compose.yml`), defaulting to zero-config local SQLite (`preppilot.db`) for immediate development.

## Quick Start

### 1. Backend
```powershell
cd backend
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
```
API docs: `http://127.0.0.1:8000/docs`

### 2. Frontend
```powershell
cd frontend
npm run dev
```
App URL: `http://localhost:5173`

### 3. Tests & Build Verification
- Backend tests: `cd backend; .\.venv\Scripts\python.exe -m pytest -v`
- Frontend TypeScript & Vite production build: `cd frontend; npm run build`

## Environment Variables (`backend/.env`)
Copy `backend/.env.example` to `backend/.env` and configure:
- `SECRET_KEY` — signing secret for JWT tokens
- `DATABASE_URL` — SQLite or PostgreSQL connection string
- `GEMINI_API_KEY` — optional Gemini API key used exclusively on the backend for video prompt regeneration
- `GOOGLE_CLIENT_ID` — optional Google OAuth client ID
