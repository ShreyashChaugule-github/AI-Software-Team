"""
agents/architect.py
====================
Architect Agent: produces high-level design, low-level design, component
breakdown, and a Mermaid system-architecture diagram.
"""
import json

from agents.base_agent import BaseAgent
from models.schemas import ArchitectOutput


class ArchitectAgent(BaseAgent):
    NAME = "Architect"
    ROLE = "Principal Software Architect"
    GOAL = (
        "Design the system architecture -- high-level design, low-level "
        "design, key components, and a Mermaid diagram -- based on the "
        "Project Manager's requirements."
    )
    TOOLS = ["documentation_search"]
    OUTPUT_SCHEMA = ArchitectOutput
    PROMPT_TEMPLATE = """
PROJECT MANAGER OUTPUT (requirements to design for):
{manager_output}

Produce:
1. high_level_design: paragraph(s) describing overall system design (client,
   API layer, service layer, database, external integrations)
2. low_level_design: paragraph(s) on module boundaries, key classes/services,
   data flow
3. components: list of major components (e.g. "Auth Service", "Payment
   Gateway Adapter", "Admin Dashboard UI")
4. mermaid_architecture: a valid Mermaid 'graph TD' or 'flowchart TD' diagram
   source (as a single string, no markdown fences) showing how components
   connect
"""

    def build_prompt(self, context):
        return self.PROMPT_TEMPLATE.format(
            manager_output=json.dumps(context["manager"], indent=2),
        )
