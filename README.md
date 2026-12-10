# AI Career Assistant

A learning project for an AI Engineering course: an assistant that parses job vacancies, compares them with a resume, writes cover letters and tracks applications.

## Status

Work in progress: the backend is being built over the course.

- [x] Web interface (`web/`)
- [x] Data: vacancies, resume, interview notes (`data/`)
- [x] First Claude API scripts
- [ ] API for vacancies, resume and applications
- [ ] Vacancy analysis and resume matching
- [ ] Chat with streaming and tool calls
- [ ] Search over notes (Postgres + pgvector, embeddings from Ollama)

For now the server only serves the interface: the page opens, but the lists are empty and the chat doesn't respond.

The interface and data are in Russian.

## Getting started

You need Python 3.12+, [uv](https://docs.astral.sh/uv/) and a Claude API key.

1. Install the dependencies:

   ```bash
   uv sync
   ```

2. Create a `.env` file in the project root (it is gitignored):

   ```
   ANTHROPIC_API_KEY=your-key
   ```

   Only the Claude API scripts need the key; the web interface runs without it.

3. Start the server from the project root:

   ```bash
   uv run uvicorn app.main:app --reload
   ```

   The interface opens at http://127.0.0.1:8000.

### Claude API examples

These scripts make real, billed requests.

```bash
uv run python app/hello_one.py   # single request with a system prompt
uv run python app/hello_two.py   # request with conversation history
```

## Structure

```
app/
  main.py          # FastAPI application
  hello_one.py     # Claude API request examples
  hello_two.py
data/
  vacancies.json   # 30 vacancies
  resume.md        # candidate's resume
  notes/           # notes from past interviews
web/               # vanilla JS interface, no build step
```

The API contract the interface expects is described in [CLAUDE.md](CLAUDE.md).
