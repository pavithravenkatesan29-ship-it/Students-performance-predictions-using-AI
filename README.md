# Student Performance Support

A lightweight student academic support app. It calculates transparent, configurable risk levels from entered academic indicators and uses Groq for explanations, recommendations, study schedules, and academic Q&A. It does **not** train or use an ML model and does not predict guaranteed exam results.

## Requirements

- Python 3.11+
- Node.js 18+
- A Groq API key for AI analysis and chat (the deterministic risk assessment remains available without it)

## Run locally

1. Copy `.env.example` to `.env` in the repository root and set `GROQ_API_KEY`.
2. Start the API:

   ```powershell
   cd backend
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   uvicorn app.main:app --reload
   ```

   The API documentation is at `http://localhost:8000/docs`. The SQLite database and Chroma collection are created on first use.
3. In a separate terminal, start the frontend:

   ```powershell
   cd frontend
   npm install
   npm run dev
   ```

   Open `http://localhost:5173`.

The backend reads `.env` from the repository root when started from `backend/`. Set `DATABASE_URL` to a PostgreSQL connection string for a persistent hosted database. Thresholds can be adjusted with the variables in `.env.example`.

## API

- `POST /api/assessments` — save assessment, calculate risk, and request Groq analysis.
- `GET /api/students/{student_id}/assessments` — list saved assessments.
- `POST /api/chat` — answer an academic question using the selected student's latest assessment and retrieved guidance.
- `GET /health` — health check.

If `GROQ_API_KEY` is missing, assessment creation still returns its rules-based risk result, with an explicit AI-unavailable message. Chat requires the key and returns HTTP 503 when it is not configured.

## Render

`render.yaml` defines a FastAPI web service, static frontend, and PostgreSQL database. Add `GROQ_API_KEY` to the backend service's environment in the Render dashboard. Set `CORS_ORIGINS` there to the deployed frontend origin before using the browser app. No deployment is run by this project setup.
