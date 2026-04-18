# Career Meta Agent Service

`career_meta_agent_service` is a FastAPI service that turns a high-level career goal into an execution plan, sends each task to an external execution agent, scores the outcomes, and stores weekly planning artifacts in Redis.

## What It Does

The service coordinates a small multi-agent workflow:

1. A strategy agent uses an LLM to create a structured plan.
2. A task translator converts each plan item into an execution-friendly prompt.
3. The service calls an external execution API for each task.
4. A feedback agent scores the results.
5. A progress tracker logs the latest feedback.
6. Weekly runs persist plan and feedback data in Redis.

## Project Structure

```text
.
├── agent/
│   ├── career_meta_agent.py
│   ├── feedback_agent.py
│   ├── progress_tracker.py
│   ├── strategy_agent.py
│   └── task_translator.py
├── config/
├── memory/
│   └── redis_store.py
├── schemas/
├── Dockerfile
├── docker-compose.yml
├── main.py
├── pyproject.toml
└── requirements.txt
```

## API Endpoints

### `GET /health`

Basic health check.

Response:

```json
{
  "status": "ok"
}
```

### `POST /query`

Creates and executes a plan for a user-supplied query.

Request:

```json
{
  "query": "Help me build visibility for a VP Engineering role",
  "mode": "interactive",
  "context": {}
}
```

Response shape:

```json
{
  "plan": {
    "week_focus": "Leadership visibility",
    "tasks": [
      {
        "type": "branding",
        "action": "Publish a leadership post about engineering org design"
      }
    ]
  },
  "results": [],
  "feedback": {
    "score": 0,
    "max_score": 0,
    "insight": "Execution quality basic"
  }
}
```

### `POST /weekly-run`

Runs the weekly planning flow using saved state from Redis.

Response shape:

```json
{
  "message": "Weekly cycle completed",
  "plan": {},
  "feedback": {}
}
```

## Environment Variables

The service expects these runtime values:

| Variable | Required | Default | Purpose |
| --- | --- | --- | --- |
| `OPENAI_API_KEY` | Yes | None | Auth for the strategy agent LLM call |
| `EXECUTION_API` | No | `http://localhost:8001/query` | External execution agent endpoint |
| `REDIS_HOST` | No | `localhost` | Redis hostname |
| `REDIS_PORT` | No | `6379` | Redis port |

## Local Development

### Prerequisites

- Python 3.13+
- Access to a running Redis instance
- Access to the external execution service referenced by `EXECUTION_API`
- An OpenAI API key

### Install

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Run

```bash
export OPENAI_API_KEY=your_key
export REDIS_HOST=localhost
export REDIS_PORT=6379
export EXECUTION_API=http://localhost:8001/query
uvicorn main:app --reload --host 0.0.0.0 --port 8001
```

## Docker

The Docker setup builds only this service. Redis is treated as an external dependency and is not started by `docker-compose.yml`.

### Build and start

```bash
docker compose up --build
```

### Current container defaults

- App port: `8001`
- Redis host from container: `host.docker.internal`
- Execution API from container: `http://host.docker.internal:8001/query`

If your Redis or execution service is reachable under a different hostname or port, override the environment values in `docker-compose.yml` or through your shell.

## Example cURL Requests

### Health check

```bash
curl http://localhost:8001/health
```

### Interactive query

```bash
curl -X POST http://localhost:8001/query \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Create a weekly plan to improve my VP Engineering readiness",
    "mode": "interactive",
    "context": {}
  }'
```

### Weekly run

```bash
curl -X POST http://localhost:8001/weekly-run
```

## Current Limitations

- The strategy agent relies on the model returning valid JSON.
- The execution API is assumed to be available and compatible with the generated task prompts.
- The feedback agent currently uses a very simple success-count scoring model.
- The progress tracker only logs feedback and does not persist rich progress history.
- Error handling is still minimal at the API boundary.

## Design Notes

See [DESIGN.md](/Users/ravinderkumar/Work/upskill/AI/AIAgent/career_meta_agent_service/DESIGN.md) for architecture, flow, and extension guidance.
