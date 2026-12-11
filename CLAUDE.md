# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

`ai-career-assistant`: a learning project for an AI Engineering course. The target is an AI career assistant that parses job vacancies, compares them with a resume, writes cover letters and tracks applications. UI text, code comments, `data/vacancies.json` and `data/resume.md` are in English; `data/notes/` is still in Russian.

The frontend (`web/`) is finished and the data (`data/`) is provided; the backend (`app/`) is built up over the course. At the time of writing `app/main.py` only serves the static frontend, and none of the `/api` endpoints below exist yet.

## Commands

Dependencies are managed with uv (Python >= 3.12). Run everything from the repo root, since `app/main.py` refers to `web` by relative path.

```bash
uv sync                                  # install dependencies
uv run uvicorn app.main:app --reload     # web app at http://127.0.0.1:8000
uv run python app/hello_one.py           # standalone Claude API scripts (make real, billed calls)
```

No tests or linter are configured.

`.env` (gitignored, loaded with `load_dotenv()`) defines `ANTHROPIC_API_KEY`, `MODEL`, `DATABASE_URL`, `OLLAMA_URL` and `EMBED_MODEL`. Only the API key is used so far. The others, along with the `psycopg`, `pgvector` and `httpx` dependencies, point to the planned stack: Postgres with pgvector, and embeddings from Ollama.

## Architecture

`web/app.js` is vanilla JS with no build step, and it is effectively the API spec for the backend. Static files are mounted at `/`, which matches every path, so **API routes must be registered before the `app.mount("/", ...)` line** in `app/main.py`.

### API contract expected by the frontend

| Endpoint | Shape |
|---|---|
| `GET /api/vacancies` | list of `{id, title, company, salary, format, city}`; `salary` is a display string, while `vacancies.json` has `salary_from`/`salary_to`/`currency` |
| `GET /api/vacancies/{id}` | must include `text` (full vacancy text) |
| `POST /api/vacancies/analyze` | `{text}` → `{salary_from, salary_to, currency, format, skills[], match: {score, strengths[], gaps[]}}`; `score` is 0–100 |
| `GET /api/applications` | list of `{company, position, status, vacancy_id?, note?}`; `status` is `sent`, `interview`, `offer` or `rejected` |
| `GET /api/resume` | `{text}` |
| `POST /api/chat` | `{messages: [{role, content}]}` → SSE stream |

The initial list/resume loads silently ignore 404s, so a missing endpoint shows up as an empty panel rather than an error. Other errors are displayed using FastAPI's `detail` field.

### Chat stream

The server is stateless: the browser sends the whole history each time, as plain text only (tool calls and results are not kept between turns). Each event is exactly `data: {json}\n\n`, with no `event:` lines, and has one of these types:

- `{type: "text", text}`: a text delta
- `{type: "tool_call", name, input}`: starts a tool block; later text goes into a new bubble
- `{type: "tool_result", name, output}`: fills the **most recent** tool block, so emit each result right after its call, even when the model requests several tools at once
- `{type: "error", message}`

The tool that records an application must be named `add_application`: the UI refreshes the applications list on that name.

### Data

- `data/vacancies.json`: 30 vacancies; `text` holds the full description.
- `data/resume.md`: the candidate's resume.
- `data/notes/sobes-*.md`: notes from past interviews, one per company, the source for chat questions such as "what was I asked about RAG?".
