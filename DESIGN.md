# Design

## Overview

The Career Meta Agent Service is an orchestration layer for career-planning workflows. It does not execute end-user tasks directly. Instead, it:

1. accepts a high-level request,
2. generates a structured plan,
3. translates each task into an execution prompt,
4. forwards tasks to another service for execution,
5. evaluates the returned results, and
6. stores weekly planning artifacts in Redis.

This keeps the service focused on planning and coordination rather than content generation or task execution.

## Core Components

### FastAPI App

File: [main.py](/Users/ravinderkumar/Work/upskill/AI/AIAgent/career_meta_agent_service/main.py)

Responsibilities:

- Exposes HTTP endpoints.
- Validates request payloads with Pydantic.
- Delegates all orchestration work to `CareerMetaAgent`.

### CareerMetaAgent

File: [agent/career_meta_agent.py](/Users/ravinderkumar/Work/upskill/AI/AIAgent/career_meta_agent_service/agent/career_meta_agent.py)

Responsibilities:

- Coordinates the end-to-end workflow.
- Handles both interactive and weekly planning flows.
- Calls the external execution API for each task in a plan.
- Aggregates execution results and feedback into a final response.

This is the main application service layer.

### StrategyAgent

File: [agent/strategy_agent.py](/Users/ravinderkumar/Work/upskill/AI/AIAgent/career_meta_agent_service/agent/strategy_agent.py)

Responsibilities:

- Generates weekly or ad hoc plans using an OpenAI model.
- Enforces a JSON-shaped output contract.
- Parses JSON from raw model text, including fenced code blocks.

Design choice:

- Parsing is handled inside the strategy layer so downstream components can work with structured Python data instead of raw LLM output.

### TaskTranslator

File: [agent/task_translator.py](/Users/ravinderkumar/Work/upskill/AI/AIAgent/career_meta_agent_service/agent/task_translator.py)

Responsibilities:

- Converts structured tasks into execution prompts tailored for the external agent.
- Applies lightweight mapping by task type such as `branding`, `networking`, and `interview`.

Design choice:

- Translation is intentionally isolated so prompt shaping can evolve without changing planning or execution orchestration.

### FeedbackAgent

File: [agent/feedback_agent.py](/Users/ravinderkumar/Work/upskill/AI/AIAgent/career_meta_agent_service/agent/feedback_agent.py)

Responsibilities:

- Evaluates execution results.
- Produces a simple score and short insight summary.

Current implementation is intentionally minimal and can be replaced later with richer quality evaluation.

### ProgressTracker

File: [agent/progress_tracker.py](/Users/ravinderkumar/Work/upskill/AI/AIAgent/career_meta_agent_service/agent/progress_tracker.py)

Responsibilities:

- Receives feedback updates after each run.
- Currently logs output to stdout.

This is a placeholder abstraction for future analytics or persistent progress tracking.

### RedisStore

File: [memory/redis_store.py](/Users/ravinderkumar/Work/upskill/AI/AIAgent/career_meta_agent_service/memory/redis_store.py)

Responsibilities:

- Reads saved state for weekly planning.
- Persists the latest plan and feedback for weekly runs.

Design choice:

- Redis connectivity is environment-driven through `REDIS_HOST` and `REDIS_PORT`, which makes the service easier to deploy in Docker and multi-service environments.

## Runtime Flow

### Interactive Request

`POST /query`

1. API receives a free-form user request.
2. `CareerMetaAgent.handle_request()` asks `StrategyAgent` for a plan.
3. The returned plan is validated as a dict with a `tasks` list.
4. Each task is translated by `TaskTranslator`.
5. Each translated task is sent to `EXECUTION_API`.
6. `FeedbackAgent` scores the results.
7. `ProgressTracker` records the feedback.
8. The API returns the plan, execution results, and feedback.

### Weekly Run

`POST /weekly-run`

1. API asks `RedisStore` for current saved state.
2. `StrategyAgent` generates a weekly plan from that state.
3. The plan is executed task by task.
4. `FeedbackAgent` scores the outcomes.
5. `ProgressTracker` records feedback.
6. `RedisStore` saves the latest plan and feedback.

## Data Contracts

### Plan Object

Expected plan format:

```json
{
  "week_focus": "string",
  "tasks": [
    {
      "type": "branding",
      "action": "Publish a leadership article"
    }
  ]
}
```

Notes:

- `tasks` must be a list.
- Each task is expected to include at least `type` and `action`.

### Execution Result

The service builds result entries like:

```json
{
  "task": {
    "type": "branding",
    "action": "Publish a leadership article"
  },
  "status": "completed",
  "output": {}
}
```

If a downstream call fails, the service returns:

```json
{
  "task": {
    "type": "branding",
    "action": "Publish a leadership article"
  },
  "status": "failed",
  "error": "connection timeout"
}
```

## External Dependencies

### OpenAI API

Used by `StrategyAgent` to generate the plan.

Risk:

- LLM output can drift from the requested JSON schema.

Current mitigation:

- Parse and validate the returned content before execution begins.

### Execution Agent Service

Configured through `EXECUTION_API`.

Expected behavior:

- Accept a JSON payload like `{"query": "..."}`.
- Return JSON that can be attached to the result set.

Risk:

- This service is a hard dependency for successful task execution.

### Redis

Used only for weekly state read and write operations.

Risk:

- Connection failures will affect weekly planning flow.

## Deployment Model

### Container

The service is packaged with:

- [Dockerfile](/Users/ravinderkumar/Work/upskill/AI/AIAgent/career_meta_agent_service/Dockerfile)
- [docker-compose.yml](/Users/ravinderkumar/Work/upskill/AI/AIAgent/career_meta_agent_service/docker-compose.yml)

The compose setup assumes:

- Redis is already running outside this repo.
- The execution agent is already running outside this repo.
- Both are reachable from the container via `host.docker.internal` unless overridden.

## Design Tradeoffs

### Strengths

- Small and easy-to-follow orchestration layer.
- Clear separation between planning, translation, execution, feedback, and memory.
- Works well as a coordinator in a broader agent ecosystem.

### Weak Spots

- No strong schema validation for task objects beyond basic shape checks.
- Endpoint-level error handling is still thin.
- The service performs synchronous downstream HTTP calls.
- The feedback and progress systems are placeholders rather than full subsystems.
- Configuration is environment-based but not yet centralized in a typed settings module.

## Recommended Next Steps

1. Add Pydantic models for plan and task schemas.
2. Move runtime settings into `config/settings.py`.
3. Return explicit API error responses for invalid plan generation and downstream execution failures.
4. Add unit tests for `StrategyAgent`, `TaskTranslator`, and `CareerMetaAgent.execute_plan()`.
5. Replace print-based progress tracking with durable storage or event logging.
6. Support retries and timeouts with clearer failure classification for downstream requests.
