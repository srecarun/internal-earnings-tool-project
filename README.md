# Internal Earnings Tool (Local-First Starter)

This project implements your PRD as a local full-stack app:

- Frontend: Next.js
- Backend: FastAPI (Python)
- AI summary: OpenAI (with fallback summary if no API key)
- PDF export: ReportLab

## What is implemented

- Search by ticker or company name (`AAPL`, `MSFT`, etc.)
- `GET /api/earnings-summary`
- `POST /api/earnings-summary/pdf`
- Structured response with:
  - summary
  - metrics
  - highlights
  - watchpoints
  - sources
- Downloadable PDF report
- Local mock data for instant testing
- Optional live lookup using Financial Modeling Prep (`FMP_API_KEY`)

## Project structure

```text
backend/
  app/
    main.py
    schemas.py
    services/
      earnings_provider.py
      summary_service.py
      pdf_service.py
  requirements.txt
  .env.example

frontend/
  app/
    layout.js
    page.js
    globals.css
  lib/
    api.js
  package.json
  .env.local.example
```

## Local setup

### 1) Backend

```powershell
cd C:\Users\aruns\OneDrive\Documentos\New project\backend
# Option A (recommended): if Python is installed on PATH
py -m venv .venv
.\.venv\Scripts\Activate.ps1

# Option B: use bundled Codex runtime Python if py/python are unavailable
# & 'C:\Users\aruns\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m venv .venv
pip install -r requirements.txt
copy .env.example .env
uvicorn app.main:app --reload --port 8000
```

Backend runs at `http://localhost:8000`.

### 2) Frontend

```powershell
cd C:\Users\aruns\OneDrive\Documentos\New project\frontend
npm install
copy .env.local.example .env.local
npm run dev
```

Frontend runs at `http://localhost:3000`.

If `npm` is not available on your machine, install Node.js LTS first (which includes npm).

## Quick start scripts

You can also run:

```powershell
cd C:\Users\aruns\OneDrive\Documentos\New project\backend
.\start.ps1
```

and in a second terminal:

```powershell
cd C:\Users\aruns\OneDrive\Documentos\New project\frontend
.\start.ps1
```

## Environment variables

Backend (`backend/.env`):

- `OPENAI_API_KEY=` (optional, recommended)
- `OPENAI_MODEL=gpt-4.1-mini`
- `FMP_API_KEY=` (optional, for live company lookup)
- `FRONTEND_ORIGIN=http://localhost:3000`

Frontend (`frontend/.env.local`):

- `NEXT_PUBLIC_BACKEND_URL=http://localhost:8000`

## API contract

### `GET /api/earnings-summary?query=AAPL`

Returns:

```json
{
  "company_name": "Apple Inc.",
  "ticker": "AAPL",
  "as_of_date": "2026-04-26",
  "summary": "....",
  "metrics": [{ "label": "Revenue (Quarter)", "value": "$90.8B" }],
  "highlights": ["..."],
  "watchpoints": ["..."],
  "sources": [{ "label": "Investor Relations", "url": "https://..." }]
}
```

### `POST /api/earnings-summary/pdf`

Body:

```json
{
  "summary": { "...same shape as GET response..." }
}
```

Returns `application/pdf` for download.

## AWS migration map

- Next.js frontend -> AWS Amplify Hosting
- FastAPI service -> AWS Lambda + API Gateway
  - Use Mangum or Lambda Web Adapter for ASGI runtime
- PDF output -> upload PDF to S3, then return pre-signed URL
- OpenAI key -> AWS Secrets Manager / SSM Parameter Store
- CORS -> allow Amplify domain in backend configuration

## Next enhancements (from your PRD)

- Batch PDF export endpoint
- Historical comparison view
- Watchlist + alert scheduling
