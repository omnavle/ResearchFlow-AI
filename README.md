# ResearchFlow AI

A multi-agent AI research assistant. You ask a question (optionally attaching
PDFs), and six LangGraph agents collaborate to plan, search, read your
documents, aggregate everything, write a structured Markdown report, and
critique/revise it before showing it to you - all streamed live to the UI.

```
Planner → Search Agent → PDF Reader → Knowledge Aggregator → Writer ⇄ Critic
```

## Stack

**Backend:** FastAPI, LangGraph, LangChain, SQLAlchemy + PostgreSQL, ChromaDB,
PyMuPDF, HuggingFace `all-MiniLM-L6-v2` embeddings, Groq LLM, Tavily +
DuckDuckGo search, Server-Sent Events for streaming.

**Frontend:** React + Vite + TypeScript, Tailwind CSS, react-markdown, jsPDF.

## Project layout

```
research-flow-ai/
├── backend/
│   └── app/
│       ├── main.py            # FastAPI app + routers
│       ├── config.py          # env var settings
│       ├── database.py        # SQLAlchemy engine/session
│       ├── models/            # ORM tables (chat, research)
│       ├── schemas/           # Pydantic request/response models
│       ├── services/          # llm, vector store, pdf parsing, search
│       ├── agents/            # the 6 LangGraph agents + graph wiring
│       ├── api/                # REST routes
│       └── core/               # logging
│   ├── tests/
│   └── requirements.txt
└── frontend/
    └── src/
        ├── components/         # ResearchForm, PdfUpload, Timeline, etc.
        ├── api/client.ts        # SSE stream parser + REST calls
        └── types/
```

## 1. Prerequisites

- Python 3.11+
- Node.js 18+
- A running PostgreSQL instance (local install, or any hosted Postgres)
- Free API keys:
  - Groq: https://console.groq.com
  - Tavily: https://tavily.com

## 2. Backend setup (no Docker)

```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

pip install -r requirements.txt

cp .env.example .env
# edit .env: set GROQ_API_KEY, TAVILY_API_KEY, and DATABASE_URL
```

Create the database (once):

```bash
# using psql
createdb researchflow
```

Run the API (tables are auto-created on startup via `init_db()`):

```bash
uvicorn app.main:app --reload --port 8000
```

The first run will download the `all-MiniLM-L6-v2` embedding model
(~80MB) - this can take a minute.

Visit http://localhost:8000/docs for interactive API docs, and
http://localhost:8000/api/health to confirm it's up.

## 3. Frontend setup

```bash
cd frontend
npm install
npm run dev
```

Visit http://localhost:5173. The Vite dev server proxies `/api/*` calls to
`http://localhost:8000` (see `vite.config.ts`), so both servers need to be
running.

## 4. Running tests

```bash
cd backend
pytest
```

## 5. How a research run works

1. You submit a question (+ optional PDFs) → `POST /api/research/stream`.
2. The backend creates a `ResearchSession` row and starts the LangGraph
   pipeline, streaming an SSE event after every agent node finishes.
3. Each event updates the timeline + (on the final event) the dashboard
   cards and Markdown report in the UI.
4. The full session (report, sources, per-agent timeline) is persisted to
   Postgres so it shows up in the History sidebar afterwards.

## Notes for extending this project

- **Parallelizing Search + PDF Reader:** currently they run sequentially
  for simplicity/traceability. `agents/graph.py` has a comment showing
  where to fan them out in parallel with LangGraph.
- **Auth:** there's no user/auth layer - add one before deploying publicly.
- **Migrations:** tables are created with `Base.metadata.create_all` for
  simplicity. For a real production app, switch to Alembic migrations.
