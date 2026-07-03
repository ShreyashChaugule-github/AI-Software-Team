"""
models/schemas.py
==================
Pydantic data contracts every agent communicates through. Because agents
speak to each other only via these strongly-typed, validated JSON schemas
(never free-text), the Manager-Worker pipeline stays deterministic and
composable -- a core "structured multi-agent communication" pattern.
"""
from __future__ import annotations

from typing import Dict, List, Optional

from pydantic import BaseModel, Field


# --------------------------------------------------------------------------- #
# Shared primitives
# --------------------------------------------------------------------------- #
class CodeFile(BaseModel):
    """A single generated source file: relative path + full text content."""
    path: str = Field(..., description="Relative file path, e.g. 'app/main.py'")
    content: str = Field(..., description="Full file contents")
    language: str = Field(default="python", description="Language for syntax/formatting hints")


class TaskItem(BaseModel):
    task_id: str
    title: str
    assigned_agent: str
    description: str
    depends_on: List[str] = Field(default_factory=list)


class RiskItem(BaseModel):
    risk: str
    impact: str = Field(..., description="low | medium | high")
    mitigation: str


class Sprint(BaseModel):
    name: str
    goals: List[str]
    duration_days: int


class SecurityFinding(BaseModel):
    category: str = Field(..., description="e.g. 'Injection', 'Auth', 'Secrets'")
    severity: str = Field(..., description="low | medium | high | critical")
    description: str
    recommendation: str


class TableSchema(BaseModel):
    name: str
    columns: List[str]
    primary_key: str
    foreign_keys: List[str] = Field(default_factory=list)


# --------------------------------------------------------------------------- #
# Per-agent output schemas
# --------------------------------------------------------------------------- #
class ManagerOutput(BaseModel):
    project_name: str
    summary: str
    functional_requirements: List[str]
    non_functional_requirements: List[str]
    user_stories: List[str]
    task_breakdown: List[TaskItem]


class ArchitectOutput(BaseModel):
    high_level_design: str
    low_level_design: str
    components: List[str]
    mermaid_architecture: str = Field(..., description="Mermaid diagram source for system architecture")


class PlannerOutput(BaseModel):
    sprints: List[Sprint]
    milestones: List[str]
    risks: List[RiskItem]
    task_dependencies: List[str]
    timeline_weeks: int


class DatabaseOutput(BaseModel):
    tables: List[TableSchema]
    schema_sql: str
    er_diagram_mermaid: str


class BackendOutput(BaseModel):
    files: List[CodeFile]
    endpoints: List[str] = Field(default_factory=list)


class FrontendOutput(BaseModel):
    files: List[CodeFile]
    folder_structure: str


class TestingOutput(BaseModel):
    files: List[CodeFile]
    coverage_summary: str


class SecurityOutput(BaseModel):
    findings: List[SecurityFinding]
    owasp_checklist: Dict[str, str]
    recommendations: List[str]


class DocumentationOutput(BaseModel):
    readme_markdown: str
    api_docs_markdown: str


class DeploymentOutput(BaseModel):
    dockerfile: str
    docker_compose_yml: str
    github_actions_yml: str
    env_example: str
    deployment_instructions: str


class AggregatorOutput(BaseModel):
    project_name: str
    output_directory: str
    files_written: int
    summary: str


# --------------------------------------------------------------------------- #
# Shared pipeline context (the "working memory" passed agent to agent)
# --------------------------------------------------------------------------- #
class ProjectContext(BaseModel):
    """Accumulates every agent's output as the pipeline progresses. This is
    the short-term / working memory shared across the whole run."""

    user_request: str
    manager: Optional[ManagerOutput] = None
    architect: Optional[ArchitectOutput] = None
    planner: Optional[PlannerOutput] = None
    database: Optional[DatabaseOutput] = None
    backend: Optional[BackendOutput] = None
    frontend: Optional[FrontendOutput] = None
    testing: Optional[TestingOutput] = None
    security: Optional[SecurityOutput] = None
    documentation: Optional[DocumentationOutput] = None
    deployment: Optional[DeploymentOutput] = None
