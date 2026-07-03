"""
agents/backend.py
==================
Backend Agent: generates the FastAPI backend -- authentication, REST APIs,
CRUD, validation, error handling, and logging -- as a set of source files.
"""
import json

from agents.base_agent import BaseAgent
from models.schemas import BackendOutput


class BackendAgent(BaseAgent):
    NAME = "Backend"
    ROLE = "Senior Backend Engineer (Python/FastAPI)"
    GOAL = (
        "Generate production-quality FastAPI backend source files -- "
        "authentication, REST endpoints, CRUD operations, Pydantic "
        "validation, centralized error handling, and structured logging -- "
        "that implement the designed schema and architecture."
    )
    TOOLS = ["documentation_search", "code_search"]
    OUTPUT_SCHEMA = BackendOutput
    PROMPT_TEMPLATE = """
REQUIREMENTS:
{manager_output}

DATABASE SCHEMA:
{database_output}

ARCHITECTURE:
{architect_output}

Produce:
1. files: a list of CodeFile objects (path, content, language="python")
   implementing a runnable FastAPI app. At minimum include:
   - app/main.py (FastAPI app instance, router includes, startup)
   - app/auth.py (JWT-based auth: hashing with passlib/bcrypt, token issuance)
   - app/models.py (Pydantic request/response models)
   - app/database.py (SQLite connection using the provided schema)
   - app/routers/*.py (CRUD endpoints per resource)
   - app/logging_config.py (structured logging setup)
   SECURITY REQUIREMENT: NEVER hard-code secrets. Load them via
   os.environ / a Settings class (e.g. `SECRET_KEY = os.environ["SECRET_KEY"]`).
   Add inline comments explaining each security-relevant decision
   (password hashing, token expiry, input validation, parameterized SQL).
2. endpoints: list of "METHOD /path" strings summarizing the API surface
"""

    def build_prompt(self, context):
        return self.PROMPT_TEMPLATE.format(
            manager_output=json.dumps(context["manager"], indent=2),
            database_output=json.dumps(context["database"], indent=2),
            architect_output=json.dumps(context["architect"], indent=2),
        )
