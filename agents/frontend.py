"""
agents/frontend.py
===================
Frontend Agent: generates React components, routing, API integration,
folder structure, and responsive UI suggestions.
"""
import json

from agents.base_agent import BaseAgent
from models.schemas import FrontendOutput


class FrontendAgent(BaseAgent):
    NAME = "Frontend"
    ROLE = "Senior Frontend Engineer (React)"
    GOAL = (
        "Generate a React frontend -- components, routing, API integration "
        "hooks, and a clean folder structure -- that consumes the backend "
        "API surface designed by the Backend agent."
    )
    TOOLS = ["documentation_search"]
    OUTPUT_SCHEMA = FrontendOutput
    PROMPT_TEMPLATE = """
REQUIREMENTS:
{manager_output}

BACKEND API ENDPOINTS:
{endpoints}

Produce:
1. files: list of CodeFile objects (path, content, language="javascript" or
   "jsx") for a React app. At minimum include:
   - src/App.jsx (routing via react-router-dom)
   - src/api/client.js (fetch/axios wrapper pointing at the backend, base
     URL from an environment variable, never hard-coded)
   - src/pages/*.jsx (one per major feature area)
   - src/components/*.jsx (reusable UI pieces)
   Use functional components + hooks. Note responsive design considerations
   in comments (mobile-first, flexbox/grid).
2. folder_structure: a text tree diagram of the generated src/ layout
"""

    def build_prompt(self, context):
        return self.PROMPT_TEMPLATE.format(
            manager_output=json.dumps(context["manager"], indent=2),
            endpoints=json.dumps(context["backend"].get("endpoints", []), indent=2),
        )
