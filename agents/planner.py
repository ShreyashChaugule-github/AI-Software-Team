"""
agents/planner.py
==================
Planner Agent: produces sprint plan, milestones, risk analysis, task
dependencies, and a development timeline.
"""
import json

from agents.base_agent import BaseAgent
from models.schemas import PlannerOutput


class PlannerAgent(BaseAgent):
    NAME = "Planner"
    ROLE = "Agile Delivery Planner"
    GOAL = (
        "Turn the architecture and requirements into an actionable sprint "
        "plan with milestones, risk analysis, dependencies, and a realistic "
        "timeline."
    )
    TOOLS = []
    OUTPUT_SCHEMA = PlannerOutput
    PROMPT_TEMPLATE = """
REQUIREMENTS:
{manager_output}

ARCHITECTURE:
{architect_output}

Produce:
1. sprints: 2-4 Sprint objects (name, goals list, duration_days)
2. milestones: list of key milestone descriptions
3. risks: 3-6 RiskItem objects (risk, impact: low|medium|high, mitigation)
4. task_dependencies: list of strings describing key ordering constraints
   (e.g. "Backend depends on Database schema completion")
5. timeline_weeks: total estimated integer number of weeks
"""

    def build_prompt(self, context):
        return self.PROMPT_TEMPLATE.format(
            manager_output=json.dumps(context["manager"], indent=2),
            architect_output=json.dumps(context["architect"], indent=2),
        )
