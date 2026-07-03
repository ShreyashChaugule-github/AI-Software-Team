"""
agents/aggregator.py
=====================
Final Aggregator: the only agent in the pipeline that does NOT call the LLM.
It deterministically assembles every prior agent's structured output into a
real, runnable project directory under outputs/<project_name>/, using the
`project_generator` MCP tool. Keeping this step deterministic (no LLM call)
guarantees the final file-write is reproducible and cannot hallucinate.
"""
from __future__ import annotations

from typing import Dict

from config import DIAGRAMS_DIR, OUTPUTS_DIR
from models.schemas import AggregatorOutput, ProjectContext
from security.security_utils import scan_for_secrets
from tools.mcp_tools import project_generator


class AggregatorAgent:
    NAME = "Final Aggregator"
    ROLE = "Release Engineer"
    GOAL = "Assemble every agent's output into one cohesive, runnable project on disk."
    TOOLS = ["project_generator"]

    def run(self, context: ProjectContext, console=None) -> AggregatorOutput:
        project_name = _slugify(context.manager.project_name)
        output_dir = f"outputs/{project_name}"

        files = []
        files.extend(_as_dicts(context.backend.files))
        files.extend(_as_dicts(context.frontend.files))
        files.extend(_as_dicts(context.testing.files))

        # Database schema
        files.append({"path": "database/schema.sql", "content": context.database.schema_sql})

        # Deployment artifacts
        files.append({"path": "Dockerfile", "content": context.deployment.dockerfile})
        files.append({"path": "docker-compose.yml", "content": context.deployment.docker_compose_yml})
        files.append({"path": ".github/workflows/ci.yml", "content": context.deployment.github_actions_yml})
        files.append({"path": ".env.example", "content": context.deployment.env_example})
        files.append({"path": "DEPLOYMENT.md", "content": context.deployment.deployment_instructions})

        # Documentation
        files.append({"path": "README.md", "content": context.documentation.readme_markdown})
        files.append({"path": "API_DOCS.md", "content": context.documentation.api_docs_markdown})

        # Security report
        files.append({
            "path": "SECURITY_REPORT.md",
            "content": _render_security_report(context.security),
        })

        # Planning docs
        files.append({"path": "PLAN.md", "content": _render_plan(context.planner)})

        # Diagrams
        files.append({"path": "diagrams/architecture.mmd", "content": context.architect.mermaid_architecture})
        files.append({"path": "diagrams/er_diagram.mmd", "content": context.database.er_diagram_mermaid})
        files.append({"path": "diagrams/agent_workflow.mmd", "content": _agent_workflow_diagram()})
        files.append({"path": "diagrams/execution_flow.mmd", "content": _execution_flow_diagram()})
        files.append({"path": "diagrams/folder_structure.mmd", "content": _folder_structure_diagram()})

        # requirements.txt for the *generated* backend (not this platform's own)
        files.append({"path": "requirements.txt", "content": _generated_backend_requirements()})

        # Independent secret re-scan of everything about to be written (defense in depth)
        combined = "\n".join(f["content"] for f in files)
        scan = scan_for_secrets(combined)
        if not scan.clean and console:
            console.print(f"[bold red]WARNING:[/bold red] potential secrets detected pre-write: {scan.findings}")

        result = project_generator(output_dir=output_dir, files=files)

        # Also persist diagrams to the platform-level diagrams/ dir for convenience
        (DIAGRAMS_DIR / f"{project_name}_architecture.mmd").write_text(
            context.architect.mermaid_architecture, encoding="utf-8"
        )

        return AggregatorOutput(
            project_name=project_name,
            output_directory=output_dir,
            files_written=result["count"],
            summary=(
                f"Generated {result['count']} files for '{project_name}' under {output_dir}/. "
                f"Secret scan: {'CLEAN' if scan.clean else 'FLAGGED - ' + ', '.join(scan.findings)}."
            ),
        )


def _as_dicts(code_files) -> list[Dict[str, str]]:
    return [{"path": f.path, "content": f.content} for f in code_files]


def _slugify(name: str) -> str:
    return "-".join("".join(c.lower() if c.isalnum() else " " for c in name).split())


def _render_security_report(security) -> str:
    lines = ["# Security Report\n"]
    lines.append("## Findings\n")
    for finding in security.findings:
        lines.append(f"- **[{finding.severity.upper()}] {finding.category}**: {finding.description}\n"
                      f"  - Recommendation: {finding.recommendation}")
    lines.append("\n## OWASP Top 10 Checklist\n")
    for category, status in security.owasp_checklist.items():
        lines.append(f"- **{category}**: {status}")
    lines.append("\n## Recommendations\n")
    for rec in security.recommendations:
        lines.append(f"- {rec}")
    return "\n".join(lines)


def _render_plan(planner) -> str:
    lines = ["# Project Plan\n", f"**Timeline:** {planner.timeline_weeks} weeks\n", "## Sprints\n"]
    for sprint in planner.sprints:
        lines.append(f"### {sprint.name} ({sprint.duration_days} days)")
        for goal in sprint.goals:
            lines.append(f"- {goal}")
    lines.append("\n## Milestones\n")
    lines.extend(f"- {m}" for m in planner.milestones)
    lines.append("\n## Risks\n")
    for risk in planner.risks:
        lines.append(f"- **{risk.risk}** (impact: {risk.impact}) -> {risk.mitigation}")
    lines.append("\n## Dependencies\n")
    lines.extend(f"- {d}" for d in planner.task_dependencies)
    return "\n".join(lines)


def _agent_workflow_diagram() -> str:
    return (
        "flowchart TD\n"
        "    Manager[Project Manager] --> Architect\n"
        "    Architect --> Planner\n"
        "    Planner --> Database\n"
        "    Database --> Backend\n"
        "    Backend --> Frontend\n"
        "    Frontend --> Testing\n"
        "    Testing --> Security\n"
        "    Security --> Documentation\n"
        "    Documentation --> Deployment\n"
        "    Deployment --> Aggregator[Final Aggregator]\n"
    )


def _execution_flow_diagram() -> str:
    return (
        "sequenceDiagram\n"
        "    participant U as User\n"
        "    participant M as Manager\n"
        "    participant P as Pipeline\n"
        "    participant A as Aggregator\n"
        "    U->>M: Natural language request\n"
        "    M->>P: Task breakdown (delegated)\n"
        "    P->>P: Architect -> Planner -> DB -> Backend -> Frontend -> Testing -> Security -> Docs -> Deploy\n"
        "    P->>A: All structured outputs\n"
        "    A->>U: Runnable project on disk\n"
    )


def _folder_structure_diagram() -> str:
    return (
        "graph TD\n"
        "    Root[project-name/] --> App[app/]\n"
        "    Root --> Src[src/]\n"
        "    Root --> Tests[tests/]\n"
        "    Root --> Database[database/]\n"
        "    Root --> Diagrams[diagrams/]\n"
        "    Root --> Docker[Dockerfile + docker-compose.yml]\n"
        "    Root --> CI[.github/workflows/]\n"
    )


def _generated_backend_requirements() -> str:
    return (
        "fastapi==0.115.0\n"
        "uvicorn[standard]==0.30.6\n"
        "pydantic==2.9.2\n"
        "sqlalchemy==2.0.35\n"
        "python-jose[cryptography]==3.3.0\n"
        "passlib[bcrypt]==1.7.4\n"
        "python-dotenv==1.0.1\n"
        "pytest==8.3.3\n"
        "httpx==0.27.2\n"
    )
