"""
orchestrator.py
================
The Manager-Worker pipeline orchestrator. This is the "Planning" +
"Task Delegation" backbone of the platform: it runs each agent in the
required order, feeding forward every prior agent's structured output as
context (delegated work product) for the next agent, and persists the run
to long-term memory when complete.

Kept separate from main.py (CLI) and api/server.py (HTTP) so both entry
points share exactly one execution path.
"""
from __future__ import annotations

from typing import Callable, Optional

from agents.aggregator import AggregatorAgent
from agents.architect import ArchitectAgent
from agents.backend import BackendAgent
from agents.database import DatabaseAgent
from agents.deployment import DeploymentAgent
from agents.documentation import DocumentationAgent
from agents.frontend import FrontendAgent
from agents.manager import ManagerAgent
from agents.planner import PlannerAgent
from agents.security import SecurityAgent
from agents.testing import TestingAgent
from config import Settings
from memory.memory_store import get_memory_store
from models.schemas import AggregatorOutput, ProjectContext
from security.security_utils import validate_user_request

# Ordered pipeline: (context_key, AgentClass). Order matters -- each agent's
# build_prompt() reads only keys already populated by earlier stages.
PIPELINE = [
    ("manager", ManagerAgent),
    ("architect", ArchitectAgent),
    ("planner", PlannerAgent),
    ("database", DatabaseAgent),
    ("backend", BackendAgent),
    ("frontend", FrontendAgent),
    ("testing", TestingAgent),
    ("security", SecurityAgent),
    ("documentation", DocumentationAgent),
    ("deployment", DeploymentAgent),
]

ProgressCallback = Optional[Callable[[str, str], None]]  # (agent_name, status) -> None


def run_pipeline(user_request: str, settings: Settings, console=None,
                  on_progress: ProgressCallback = None) -> AggregatorOutput:
    """Execute the full 10-agent pipeline + Final Aggregator.

    Args:
        user_request: raw natural-language project description
        settings:     loaded Settings (holds the Gemini API key, etc.)
        console:      optional Rich Console for live progress (CLI use)
        on_progress:  optional callback invoked as (agent_name, status)

    Returns:
        AggregatorOutput describing where the generated project was written.
    """
    clean_request = validate_user_request(user_request)
    context = ProjectContext(user_request=clean_request)
    context_dict = {"user_request": clean_request}

    for key, agent_cls in PIPELINE:
        agent = agent_cls(settings, console=console)
        if on_progress:
            on_progress(agent.NAME, "working")
        output = agent.run(context_dict)
        setattr(context, key, output)
        context_dict[key] = output.model_dump()
        if on_progress:
            on_progress(agent.NAME, "done")

    if on_progress:
        on_progress(AggregatorAgent.NAME, "working")
    result = AggregatorAgent().run(context, console=console)
    if on_progress:
        on_progress(AggregatorAgent.NAME, "done")

    get_memory_store().save_run(
        user_request=clean_request,
        project_name=result.project_name,
        output_dir=result.output_directory,
        summary=context.manager.summary,
    )
    return result
