"""
agents/deployment.py
=====================
Deployment Agent: generates Dockerfile, docker-compose.yml, GitHub Actions
CI/CD workflow, .env.example, and deployment instructions.
"""
import json

from agents.base_agent import BaseAgent
from models.schemas import DeploymentOutput


class DeploymentAgent(BaseAgent):
    NAME = "Deployment"
    ROLE = "DevOps / Platform Engineer"
    GOAL = (
        "Produce a Dockerfile, docker-compose.yml, GitHub Actions CI/CD "
        "workflow, .env.example, and clear deployment instructions for the "
        "generated FastAPI + React project."
    )
    TOOLS = ["documentation_search"]
    OUTPUT_SCHEMA = DeploymentOutput
    PROMPT_TEMPLATE = """
BACKEND FILE PATHS:
{backend_paths}

FRONTEND FILE PATHS:
{frontend_paths}

TEST FILE PATHS:
{test_paths}

Produce:
1. dockerfile: multi-stage Dockerfile for the FastAPI backend (non-root user,
   pinned base image, minimal layers)
2. docker_compose_yml: compose file running the backend (and frontend if
   applicable) with environment variables referenced (never hard-coded values)
3. github_actions_yml: a .github/workflows/ci.yml running lint + pytest on
   push/PR, using ${{{{ secrets.* }}}} for any credentials, never literal values
4. env_example: a .env.example listing every required environment variable
   name with a placeholder value (no real secrets)
5. deployment_instructions: step-by-step Markdown instructions to build, run
   locally, and deploy
"""

    def build_prompt(self, context):
        backend = context["backend"].get("files", [])
        frontend = context["frontend"].get("files", [])
        testing = context["testing"].get("files", [])
        return self.PROMPT_TEMPLATE.format(
            backend_paths=json.dumps([f["path"] for f in backend], indent=2),
            frontend_paths=json.dumps([f["path"] for f in frontend], indent=2),
            test_paths=json.dumps([f["path"] for f in testing], indent=2),
        )
