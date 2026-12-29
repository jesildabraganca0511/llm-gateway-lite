# llm-gateway-lite

A small, production-style API gateway in front of a large language model (LLM).
It accepts chat requests, calls the LLM asynchronously, streams answers back
word by word, and logs every call to PostgreSQL so you can see **latency, usage
and error rates** per model.

> Built as a focused practice project for backend skills in AI engineering:
> async APIs, validation, error handling, streaming, databases, migrations and tests.

---

## Why this project

Most of the work around an LLM in production is backend engineering: handling
slow or failing API calls, validating input, streaming responses and keeping an
eye on cost and latency. This project puts those pieces into one small service
you can run locally in a few minutes.

## Features

- **Async chat endpoint** that calls the LLM with `httpx.AsyncClient`, so the server stays responsive while waiting
- **Streaming responses** with Server-Sent Events (SSE), so answers appear word by word
- **Request validation** with Pydantic: bad input returns a clear `422`
- **Clean error handling**: LLM failures and timeouts return `502` / `503` with a consistent JSON error, never a raw `500`
- **Request logging to PostgreSQL** with SQLAlchemy: prompt, model, latency, status and timestamp for every call
- **Usage stats endpoint**: call count, average latency and error rate per model, computed with a single SQL aggregation
- **Paginated logs** with `limit` / `offset`
- **Database migrations** with Alembic
- **Tests** with pytest and FastAPI's TestClient, with the LLM mocked so tests never make real API calls
- **Config from environment variables** with pydantic-settings; no secrets in the code

## Architecture

```mermaid
flowchart LR
    C[Client] -->|POST /v1/chat| A[FastAPI app]
    C -->|GET /v1/chat/stream| A
    A -->|async HTTP| L[LLM API]
    A -->|log each call| D[(PostgreSQL)]
    C -->|GET /v1/logs, /v1/stats| A
    A -->|query| D
```

## Tech stack

| Area | Tools |
| --- | --- |
| API | FastAPI, Pydantic |
| HTTP client | httpx (async) |
| Streaming | Server-Sent Events |
| Database | PostgreSQL, SQLAlchemy |
| Migrations | Alembic |
| Config | pydantic-settings, `.env` |
| Testing | pytest, TestClient, `unittest.mock` |
| Packaging | uv |

## API endpoints

| Method | Path | Description | Main status codes |
| --- | --- | --- | --- |
| `GET` | `/health` | Service health check | 200 |
| `POST` | `/v1/chat` | Send a prompt, get the full answer with model and latency | 200, 422, 502, 503 |
| `GET` | `/v1/chat/stream?prompt=...` | Stream the answer word by word (SSE) | 200, 422, 502, 503 |
| `GET` | `/v1/logs?limit=20&offset=0` | Paginated request logs, newest first (`limit` max 50) | 200, 422 |
| `GET` | `/v1/stats` | Calls, average latency and error rate per model | 200 |

Interactive docs are available at `http://127.0.0.1:8000/docs` once the app is running.

## Getting started

### Prerequisites

- Python 3.11+
- [uv](https://docs.astral.sh/uv/)
- PostgreSQL running locally
- An LLM API key (e.g. Groq). <!-- TODO: say which provider you used, or that a fake LLM runs when no key is set -->

### 1. Clone and install

```bash
git clone https://github.com/<your-username>/llm-gateway-lite.git
cd llm-gateway-lite
uv sync
```

### 2. Configure environment

Copy the example file and fill in your values:

```bash
cp .env.example .env
```

<!-- TODO: list the exact variable names you used in your Settings class -->
| Variable | Description |
| --- | --- |
| `LLM_API_KEY` | API key for the LLM provider |
| `LLM_MODEL` | Default model name |
| `DATABASE_URL` | PostgreSQL connection URL |

### 3. Create the database tables

Create an empty database in PostgreSQL, then run the migrations:

```bash
uv run alembic upgrade head
```

### 4. Run the app

<!-- TODO: replace with the exact command you use -->
```bash
uv run fastapi dev <path/to/main.py>
```

## Example requests

**Chat:**

```bash
curl -X POST http://127.0.0.1:8000/v1/chat \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Explain what an API gateway does in one sentence."}'
```

**Stream** (`-N` shows the words as they arrive):

```bash
curl -N "http://127.0.0.1:8000/v1/chat/stream?prompt=Tell%20me%20about%20SSE"
```

**Logs and stats:**

```bash
curl "http://127.0.0.1:8000/v1/logs?limit=5&offset=0"
curl http://127.0.0.1:8000/v1/stats
```

<!-- TODO: paste one real (short) response from /v1/stats here -->

## Running tests

```bash
uv run pytest
```

The LLM is mocked in tests, so they run offline, quickly and for free. Tests cover:

- health check
- successful chat
- `422` on invalid input
- `502` / `503` when the LLM call fails or times out
- pagination of logs
- stats aggregation
- streaming output

## Design decisions

- **Async LLM calls.** An LLM call spends most of its time waiting on the network. With `async` endpoints and `httpx.AsyncClient`, the server can handle other requests during that wait instead of blocking.
- **Streaming with SSE.** Users see the answer start immediately instead of waiting for the full response. SSE is simple, works over plain HTTP and fits one-way streaming from server to client.
- **502 / 503 instead of 500.** If the LLM provider fails, that's an upstream problem, not a bug in this service. Mapping it to `502`/`503` with a clear message tells clients what happened and whether retrying makes sense.
- **Logging to PostgreSQL.** Every call is stored so latency, usage and error rate can be analysed with plain SQL. This is the starting point for cost and performance monitoring.
- **Offset pagination for logs.** Simple and fine for a small, append-only table. For very large or fast-growing logs, cursor pagination (e.g. "after this id") would avoid duplicates and stay fast.
- **Migrations with Alembic.** The schema is versioned in code, so anyone can recreate the database from a clean clone with one command.

## Project structure

<!-- TODO: replace with your actual layout -->
```
llm-gateway-lite/
├── src/
│   └── <package>/
│       ├── main.py          # app setup, routers, exception handlers
│       ├── config.py        # Settings (pydantic-settings)
│       ├── schemas.py       # Pydantic request/response models
│       ├── models.py        # SQLAlchemy models
│       ├── db.py            # engine and session
│       ├── llm.py           # async LLM client
│       ├── exceptions.py    # custom exceptions
│       └── routers/         # /v1 endpoints
├── alembic/                 # migrations
├── tests/
├── .env.example
├── pyproject.toml
└── README.md
```

## What I'd add next

- Retries with exponential backoff and a fallback model
- Rate limiting and API-key authentication
- Token counting and estimated cost per request in the logs and stats
- Docker Compose for the app and PostgreSQL
- CI with GitHub Actions (lint, type-check, tests)

