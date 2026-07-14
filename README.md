# HomeOS

HomeOS is an AI chief of staff for families. This first vertical slice implements a deterministic Morning Brief API that turns household schedules and tasks into a structured daily brief with conflicts, urgency, and suggested next actions backed by source references.

The monorepo currently prioritizes the Python backend in `apps/api`, keeps a minimal placeholder Next.js app in `apps/web`, reserves `packages/agentlab` for future agent experimentation, and stores product and architecture docs in `docs`.

## Architecture

```mermaid
flowchart TD
    Client[Client or future web app] --> API[FastAPI API]
    API --> Service[Morning brief service]
    Service --> ORM[SQLAlchemy models]
    ORM --> DB[(SQLite)]
    Service --> Brief[Structured MorningBrief JSON]
```

The deterministic briefing flow keeps facts and scheduling logic in code:

- households define the timezone boundary for a day
- calendar events are filtered into the requested local day
- tasks are classified as overdue, due today, and high priority
- overlaps are detected per member
- the generated brief is stored with explicit source references to event and task IDs

## Repository Layout

```text
homeos/
├── apps/
│   ├── api/
│   └── web/
├── docs/
├── packages/
│   └── agentlab/
├── .env.example
├── pyproject.toml
└── workflow.md
```

## Setup

Requirements:

- Python 3.12+
- `uv`
- Node.js 20+ only if you want to run the placeholder web app

Install dependencies:

```bash
uv sync --dev
```

Configure environment:

```bash
cp .env.example .env
```

The default database points at `apps/api/homeos.db`.

## Run Locally

Start the API:

```bash
uv run uvicorn app.main:app --app-dir apps/api --reload
```

Health check:

```bash
curl http://127.0.0.1:8000/health
```

The API seeds a sample Patel family on startup if it does not already exist.

## Example Usage

Generate a morning brief for the seeded household:

```bash
curl -X POST "http://127.0.0.1:8000/households/1/morning-briefs/generate?brief_date=2026-07-15"
```

Sample response shape:

```json
{
  "id": 1,
  "household_id": 1,
  "brief_date": "2026-07-15",
  "content": {
    "date": "2026-07-15",
    "schedule": [],
    "conflicts": [],
    "needs_attention": [],
    "suggested_actions": [],
    "source_references": []
  },
  "generated_at": "2026-07-14T00:00:00+00:00"
}
```

Create a household:

```bash
curl -X POST http://127.0.0.1:8000/households \
  -H "Content-Type: application/json" \
  -d '{"name":"Garcia Family","timezone":"America/New_York"}'
```

## Tests, Lint, and Types

Run formatting and lint fixes:

```bash
uv run ruff format .
uv run ruff check . --fix
```

Run type checking:

```bash
uv run mypy apps/api
```

Run tests:

```bash
uv run pytest
```

## Design Decisions

- Deterministic briefing logic comes first so date arithmetic, conflict detection, and urgency rules are testable and auditable.
- Source references are attached to every factual item so the system can justify each statement and recommendation.
- SQLite keeps the first milestone simple while SQLAlchemy models preserve a migration path to Postgres later.
- The frontend is intentionally minimal because the main milestone is the backend slice and domain model.

## Scaling Considerations

If usage grows by 100x:

- move from SQLite to Postgres for concurrent writes and stronger operational tooling
- separate write APIs from brief-generation workers
- add job queues for scheduled morning brief generation per household timezone
- cache read-heavy brief retrieval and idempotent daily generation results
- ingest external calendars and tasks asynchronously with retry handling
- introduce per-household rate limiting and observability around generation latency and failures
- partition agent runs and briefs by household and date for easier archival

## Limitations

- Morning Brief generation is deterministic and rule-based; it does not yet personalize tone or tradeoffs with an LLM.
- Authentication, authorization, and external calendar integrations are not implemented.
- There are no database migrations yet; schema creation is automatic for this milestone.
- The web app is only a placeholder.
