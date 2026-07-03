# AI Software Engineering Team

**A Multi-Agent Autonomous Software Development Platform powered by Google Gemini, built for the Kaggle "5-Day AI Agents Intensive" Vibe Coding Capstone.**

Turn one natural-language sentence into a complete, runnable software
project: requirements, architecture, database, backend, frontend, tests,
security review, documentation, and deployment config.

```
python main.py run "Create a Food Delivery application with authentication, payments, admin dashboard and REST APIs."
```

---

## Problem Statement

Building a new software project's initial scaffolding -- requirements,
architecture, schema, boilerplate API/UI code, tests, security review,
docs, and deployment config -- is repetitive, time-consuming, and easy to
under-invest in (especially security and documentation). Teams need a
disciplined, consistent way to go from idea to first runnable draft.

## Solution

An autonomous **Manager-Worker multi-agent pipeline**: a Project Manager
agent breaks the request into delegated tasks; nine specialist agents each
own one concern (architecture, planning, database, backend, frontend,
testing, security, documentation, deployment); a deterministic Final
Aggregator assembles everything into a real project directory. Agents
communicate exclusively through validated, structured JSON (Pydantic
schemas), so the hand-offs are reliable and testable, not just plausible
prose.

## Architecture

```mermaid
flowchart TD
    U[User: natural language request] --> M[Project Manager Agent]
    M --> A[Architect Agent]
    A --> P[Planner Agent]
    P --> D[Database Agent]
    D --> B[Backend Agent]
    B --> F[Frontend Agent]
    F --> T[Testing Agent]
    T --> S[Security Agent]
    S --> DOC[Documentation Agent]
    DOC --> DEP[Deployment Agent]
    DEP --> AGG[Final Aggregator]
    AGG --> OUT[Runnable project in outputs/]
```

Every arrow is a real data hand-off: each agent's output is validated
against a Pydantic schema, then passed as JSON context into the next
agent's prompt (see `orchestrator.py`).

## Agent Workflow

| Order | Agent | Produces |
|---|---|---|
| 1 | Project Manager | Functional/non-functional requirements, user stories, task breakdown |
| 2 | Architect | High/low-level design, components, Mermaid architecture diagram |
| 3 | Planner | Sprints, milestones, risk analysis, dependencies, timeline |
| 4 | Database | SQLite schema, indexes, relationships, ER diagram |
| 5 | Backend | FastAPI app: auth, REST CRUD, validation, error handling, logging |
| 6 | Frontend | React components, routing, API integration, folder structure |
| 7 | Testing | pytest unit + integration tests, coverage summary |
| 8 | Security | OWASP review, secret scan, recommendations |
| 9 | Documentation | README.md, API_DOCS.md |
| 10 | Deployment | Dockerfile, docker-compose.yml, GitHub Actions CI, .env.example |
| - | **Final Aggregator** (no LLM call) | Writes every artifact above to `outputs/<project>/` |

## Capstone Concepts Demonstrated

- ✅ **Multi-Agent System** -- 10 specialist agents + aggregator, Manager-Worker architecture (`agents/`, `orchestrator.py`)
- ✅ **MCP Server** -- real Model Context Protocol server exposing 7 tools to any MCP client (`mcp_server/server.py`)
- ✅ **Agent Skills** -- reusable, composable skill definitions (`skills/skill_registry.py`)
- ✅ **Security Features** -- input validation, prompt-injection defense, secret scanning, path-traversal protection, rate limiting, dedicated Security Agent (`security/`, `agents/security.py`)
- ✅ **Deployability** -- Dockerfile, docker-compose.yml, GitHub Actions CI, .env.example, FastAPI wrapper (`api/server.py`)
- ✅ **Tool Calling** -- agents invoke MCP tools (`file_reader`, `code_search`, `project_generator`, etc.) via an allow-listed registry (`tools/mcp_tools.py`)
- ✅ **Planning** -- dedicated Planner agent producing sprints/milestones/risks/timeline
- ✅ **Reasoning** -- structured system+user prompts per agent, schema-validated JSON output with automatic retry (`agents/base_agent.py`)
- ✅ **Task Delegation** -- Manager agent decomposes the request into a `task_breakdown` assigned to named downstream agents
- ✅ **Memory** -- working memory (`ProjectContext` shared across the run) + long-term memory (`memory/memory_store.py`, a local JSON run-history store that grounds future Manager prompts with related past projects)

## Features

- Natural-language input, fully generated project output
- Live CLI progress via Rich (`Manager working...`, `Architect finished...`, etc.)
- Auto-generated Mermaid diagrams: architecture, ER diagram, agent workflow, execution flow, folder structure
- Independent, code-level secret scan before any file is written to disk
- Run history / long-term memory (`python main.py history`)
- Callable as a CLI, or as an HTTP API (`python main.py serve`)

## Installation

```bash
git clone <this-repo>
cd ai-software-team
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# edit .env and set GOOGLE_API_KEY (see "What you need to provide" below)
```

## Usage

```bash
# Interactive
python main.py run

# One-shot
python main.py run "Build an inventory management system."

# View past runs (long-term memory)
python main.py history

# Launch as an HTTP API (POST /generate {"description": "..."})
python main.py serve

# Launch the MCP server standalone (for external MCP clients)
python -m mcp_server.server

# Run the platform's own test suite (no API key needed -- pure unit tests)
pytest -v
```

## What You Need to Provide

| Requirement | What to use | Why |
|---|---|---|
| **API key** | `GOOGLE_API_KEY` -- a Gemini API key from [aistudio.google.com/apikey](https://aistudio.google.com/apikey) | This is the **only** external API key the platform needs. Every agent's reasoning is powered by Gemini. |
| **Database** | **SQLite** (built into Python, zero setup) | Used both for the platform's own run-history memory (`memory/store/history.json` + optional `app.db`) and as the default schema target the Database/Backend agents design for generated projects. No external database server, host, port, username, or password is required. |

Put the API key in a local `.env` file (never commit it):
```
GOOGLE_API_KEY=your_gemini_api_key_here
```

## Project Structure

```
ai-software-team/
├── agents/            # 10 specialist agents + Final Aggregator
├── skills/            # Reusable Agent Skills registry
├── tools/             # MCP tool implementations
├── mcp_server/        # Standalone MCP server (exposes tools externally)
├── prompts/           # Prompt architecture documentation
├── models/            # Pydantic schemas (agent I/O contracts)
├── memory/            # Long-term run-history memory (JSON store)
├── security/          # Input validation, secret scanning, prompt-injection defense
├── api/                # FastAPI wrapper around the pipeline
├── outputs/           # Generated projects land here
├── diagrams/           # Copy of generated architecture diagrams
├── examples/           # Sample prompts
├── tests/              # Platform's own unit tests
├── orchestrator.py     # Manager-Worker pipeline execution
├── main.py             # Typer CLI entry point
├── config.py            # Environment-based settings
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── .env.example
└── README.md
```

## Screenshots

_Placeholder -- add a terminal screenshot of `python main.py run` and a
sample `outputs/<project>/README.md` here._

## Future Improvements

- Parallelize independent agents (e.g. Frontend and Testing can start once Backend is done, without waiting on Documentation)
- Swap the hand-rolled Manager-Worker loop for Google ADK's native orchestration primitives
- Add a real vector-store-backed long-term memory for richer cross-project retrieval
- Stream agent output token-by-token in the CLI instead of waiting for full JSON
- Add a web UI on top of the FastAPI wrapper
