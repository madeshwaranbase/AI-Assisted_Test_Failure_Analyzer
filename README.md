# AI Test Intelligence Platform

An enterprise-style, runnable MVP for collecting automated-test evidence, classifying failures,
generating AI-assisted root-cause analysis, tracking history, and preparing Jira bug drafts.

## Architecture
- **API:** FastAPI, Pydantic, SQLAlchemy
- **Database:** PostgreSQL (SQLite fallback for local development)
- **AI:** provider abstraction for Anthropic Claude and OpenAI; deterministic rules work without keys
- **UI:** React + TypeScript + Vite
- **Integrations:** Pytest/JUnit XML ingestion, Selenium/Playwright evidence formats, Jira draft adapter
- **MCP:** optional MCP server exposing analysis tools
- **Ops:** Docker Compose, health endpoint, pytest, GitHub Actions

## Quick start (Docker)
1. Copy `.env.example` to `.env`.
2. Optionally add `ANTHROPIC_API_KEY` and/or `OPENAI_API_KEY`.
3. Run `docker compose up --build`.
4. Open:
   - UI: http://localhost:5173
   - API docs: http://localhost:8000/docs
   - Health: http://localhost:8000/health

The app works without AI credentials using deterministic classification. AI calls are opt-in when a provider key exists.

## Local development
### Backend
```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```
### Frontend
```bash
cd frontend
npm install
npm run dev
```

## API overview
- `GET /health` — service and database status
- `POST /api/v1/evidence` — upload `.xml`, `.json`, `.txt`, `.log`, `.md`, `.zip`
- `GET /api/v1/analyses` — list recent analyses
- `GET /api/v1/analyses/{id}` — analysis detail
- `POST /api/v1/analyses/{id}/reanalyze` — re-run analysis
- `POST /api/v1/analyses/{id}/jira-draft` — create a local Jira draft (no Jira account required)
- `GET /api/v1/metrics` — summary metrics

## Evidence formats
- JUnit XML / Pytest `--junitxml=report.xml`
- JSON test result documents
- Text logs and stack traces
- ZIP bundles containing supported evidence files

## AI provider configuration
Set `AI_PROVIDER=auto|anthropic|openai|rules`. `auto` selects Anthropic first, then OpenAI,
then deterministic rules. Never commit `.env`; credentials are read from environment variables.

## Security and production hardening
This repository is a portfolio-grade reference implementation, not a certified production service.
Before enterprise deployment add SSO/OIDC, RBAC, tenant isolation, secret-manager integration,
malware scanning and quotas for uploads, PII redaction, audit retention policies, managed database
backups, distributed tracing, rate limiting, and human approval before creating external Jira issues.
The Jira adapter intentionally creates drafts only until credentials and project permissions are configured.

## Tests
```bash
cd backend
pytest -q
```
