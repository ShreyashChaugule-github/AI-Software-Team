"""
agents/documentation.py
========================
Documentation Agent: generates the project README and API documentation.
"""
import json

from agents.base_agent import BaseAgent
from models.schemas import DocumentationOutput


class DocumentationAgent(BaseAgent):
    NAME = "Documentation"
    ROLE = "Technical Writer"
    GOAL = (
        "Write a professional README (problem statement, solution, "
        "architecture, features, installation, usage, project structure, "
        "future improvements) and API documentation for the generated "
        "project."
    )
    TOOLS = []
    OUTPUT_SCHEMA = DocumentationOutput
    PROMPT_TEMPLATE = """
PROJECT SUMMARY:
{manager_output}

ARCHITECTURE:
{architect_output}

API ENDPOINTS:
{endpoints}

Produce:
1. readme_markdown: a complete README.md (in Markdown) with sections:
   Problem Statement, Solution, Architecture (embed the mermaid diagram in a
   ```mermaid fence), Agent Workflow, Features, Installation, Usage, Project
   Structure, Screenshots Placeholder, Future Improvements. For Installation,
   note that deployment artifacts (Dockerfile, docker-compose.yml, CI
   workflow) are generated separately by the Deployment agent.
2. api_docs_markdown: Markdown documenting each endpoint (method, path,
   request/response shape, auth requirement)
"""

    def build_prompt(self, context):
        return self.PROMPT_TEMPLATE.format(
            manager_output=json.dumps(context["manager"], indent=2),
            architect_output=json.dumps(context["architect"], indent=2),
            endpoints=json.dumps(context["backend"].get("endpoints", []), indent=2),
        )
