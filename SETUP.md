# CredArt — setup on a fresh machine

Clone → configure two `.env` files → install → run four services. About 15 minutes,
most of it `npm install` and `pip install`.

The demo Supabase database already contains the schema, catalogue and demo personas,
so a second laptop pointed at the same `DATABASE_URL` needs **no migration or seeding** —
skip straight to step 5.

## 0. Prerequisites

| Tool | Version used | Notes |
|---|---|---|
| Python | 3.12 | 3.11+ works |
| Node | 24 | 18+ works |
| PowerShell | Windows | commands below are PowerShell |

## 1. Clone

```powershell
git clone https://github.com/Batista31/CREDART-PRESENTATION.git
cd CREDART-PRESENTATION
```

## 2. Secrets (not in git — copy them across yourself)

Two files, both gitignored. Copy from the template and paste in the real values
from the original machine (or share them over something private — never commit them).

```powershell
copy backend\.env.example backend\.env
copy db\.env.example db\.env
```

- `db\.env` → `DATABASE_URL` and `DIRECT_URL` are the only two that matter.
  Use **`DIRECT_URL`** (session mode, port 5432), not the pgbouncer pooler —
  asyncpg's prepared statements need it.
- `backend\.env` → every key is optional; services degrade gracefully. For the full
  demo set `GROQ_API_KEY`, `GEMINI_API_KEY`, `DUFFEL_API_KEY`, `TANGO_API_*`, `REDIS_URL`.

> **Watch the Groq key names.** The code reads `GROQ_API_KEY_2` / `GROQ_API_KEY_3`
> *with* the underscore. Naming them `GROQ_API_KEY2` silently loads only one key
> and you lose the rotation fallback.

## 3. Backend install

```powershell
cd backend
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
cd ..
```

## 4. Frontend install

```powershell
cd frontend
npm install
cd ..
```

## 5. Run

One command launches all four services in order, resets the demo personas and
runs preflight:

```powershell
.\run_demo.ps1 -Reset -Preflight
```

Or start them by hand, each in its own terminal, **in this order** (the backend
connects to the MCP server and storefront at startup):

```powershell
backend\.venv\Scripts\python db\run_reset.py                                # demo personas

cd backend; .venv\Scripts\python -m mcp_server                              # 1. MCP        :8000
cd backend; .venv\Scripts\python -m uvicorn storefront.app:app --port 8002  # 2. storefront :8002
cd backend; .venv\Scripts\python -m uvicorn api.main:app --port 8001        # 3. backend    :8001
cd frontend; npm run dev                                                    # 4. frontend   :5173
```

Open <http://localhost:5173>. API docs at <http://localhost:8001/docs>.

## 6. Verify

```powershell
cd backend; .venv\Scripts\python demo_preflight.py
```

Prints PASS/FAIL per dependency and ends with **ALL SYSTEMS GO**. It also confirms
`bank_data_source=mcp` (the MCP server was reached, not the in-process fallback).

Quick manual check — `GET /health` should report:

```json
{"status":"ok","embedding_provider":"gemini","session_backend":"redis","bank_data_source":"mcp"}
```

`session_backend` falls back to `memory` without `REDIS_URL`; that's fine for a demo.

## Rebuilding the database from scratch (only if you need a NEW database)

Not needed for a second laptop on the shared demo DB. If you're standing up a
fresh Supabase project:

```powershell
cd db
npm install
npx prisma migrate deploy                                   # migrations 0001–0010
cd ..\backend
.venv\Scripts\python seed_catalogue.py                      # catalogue from JSON
.venv\Scripts\python ingest_embeddings.py                   # re-embed (always after a reseed)
..\backend\.venv\Scripts\python ..\db\run_reset.py          # demo personas
```

Deleting benefits cascades to `benefit_embeddings`, so **always re-embed after a
catalogue reseed**.

## Before a demo

Read [`DEMO_RUNBOOK.md`](./DEMO_RUNBOOK.md) — the rehearsed 5-act script, the
talking points, and what to do if a live provider fails mid-demo.

`db\run_reset.py` is safe to re-run at any time, including mid-demo (~2s), and
restores both personas' points, expiry and CMR to spec.

## Troubleshooting

| Symptom | Cause / fix |
|---|---|
| `P1001 can't reach database` | Using the pooler host. Use `DIRECT_URL` (:5432). |
| `bank_data_source=inprocess` | MCP server (:8000) isn't running — start it *before* the backend. |
| Port 5173 in use | Vite auto-picks the next free port; read the URL it prints. |
| LLM replies slow or templated | Groq/Gemini key missing or rate-limited — it degrades to templates by design. |
| `python-dotenv could not parse` warning | Harmless malformed line in `backend\.env`; keys after it still load. |
