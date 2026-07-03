"""
agents/manager.py
==================
Project Manager Agent: entry point of the pipeline. Breaks the raw user
request into functional/non-functional requirements, user stories, and a
task breakdown delegated to the specialist agents downstream.
"""
from agents.base_agent import BaseAgent
from models.schemas import ManagerOutput


class ManagerAgent(BaseAgent):
    NAME = "Project Manager"
    ROLE = "Senior Technical Project Manager"
    GOAL = (
        "Analyze the user's natural-language software request and produce "
        "clear functional requirements, non-functional requirements, user "
        "stories, and a delegated task breakdown across the specialist team "
        "(Architect, Planner, Database, Backend, Frontend, Testing, "
        "Security, Documentation, Deployment)."
    )
    TOOLS = ["documentation_search"]
    OUTPUT_SCHEMA = ManagerOutput
    PROMPT_TEMPLATE = """
{request}

MEMORY DIGEST (related past projects this platform has built before):
{memory_digest}

Produce:
1. A concise project_name (kebab-case-friendly, human readable)
2. A one-paragraph summary
3. 5-10 functional_requirements
4. 4-8 non_functional_requirements (performance, scalability, availability, etc.)
5. 5-10 user_stories in "As a <role>, I want <goal>, so that <benefit>" form
6. A task_breakdown: one TaskItem per downstream agent (architect, planner,
   database, backend, frontend, testing, security, documentation, deployment),
   each with a unique task_id, title, assigned_agent, description, and
   depends_on referencing prerequisite task_ids (e.g. backend depends_on
   ["database", "architect"]).
"""

    def build_prompt(self, context):
        from security.security_utils import sanitize_for_prompt
        from memory.memory_store import get_memory_store

        request = context["user_request"]
        digest = get_memory_store().memory_digest(request)
        return self.PROMPT_TEMPLATE.format(
            request=sanitize_for_prompt(request),
            memory_digest=digest,
        )
