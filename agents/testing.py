"""
agents/testing.py
==================
Testing Agent: generates pytest unit + integration tests and a coverage
summary for the backend produced upstream.
"""
import json

from agents.base_agent import BaseAgent
from models.schemas import TestingOutput


class TestingAgent(BaseAgent):
    NAME = "Testing"
    ROLE = "QA / Test Automation Engineer"
    GOAL = (
        "Write pytest unit and integration tests covering the backend's "
        "endpoints, auth flow, and CRUD logic, plus a coverage summary."
    )
    TOOLS = ["code_search", "terminal_runner"]
    OUTPUT_SCHEMA = TestingOutput
    PROMPT_TEMPLATE = """
BACKEND FILES (paths + summaries):
{backend_file_paths}

BACKEND ENDPOINTS:
{endpoints}

Produce:
1. files: list of CodeFile objects (path under tests/, content, language="python")
   using pytest + FastAPI's TestClient / httpx. Include unit tests for
   business logic and integration tests per endpoint (happy path + at least
   one failure/validation case each).
2. coverage_summary: a short prose + bullet summary of what is covered and
   estimated coverage percentage
"""

    def build_prompt(self, context):
        backend = context["backend"]
        paths = [f["path"] for f in backend.get("files", [])]
        return self.PROMPT_TEMPLATE.format(
            backend_file_paths=json.dumps(paths, indent=2),
            endpoints=json.dumps(backend.get("endpoints", []), indent=2),
        )
