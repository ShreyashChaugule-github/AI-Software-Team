"""
skills/skill_registry.py
=========================
"Agent Skills" -- reusable, named capability units that agents compose.

A Skill packages a focused instruction fragment + the tools it typically
needs, so multiple agents can share the same well-tested capability instead
of duplicating prompt logic. For example, both the Backend and Frontend
agents reuse the CODE_GENERATION skill; the Documentation agent reuses
API_DESIGN's terminology.

This mirrors how Google ADK / Claude "Agent Skills" work: composable,
declarative units of expertise that get attached to an agent rather than
being hard-coded per-agent.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List


@dataclass(frozen=True)
class Skill:
    name: str
    description: str
    instructions: str
    recommended_tools: List[str] = field(default_factory=list)


SKILLS: Dict[str, Skill] = {
    "requirement_analysis": Skill(
        name="Requirement Analysis",
        description="Extract functional/non-functional requirements and user stories from a natural-language request.",
        instructions=(
            "Decompose the request into atomic, testable requirements. Separate "
            "functional (what the system does) from non-functional (how well it "
            "does it: performance, security, scalability). Write user stories in "
            "'As a X, I want Y, so that Z' form."
        ),
        recommended_tools=["documentation_search"],
    ),
    "architecture_design": Skill(
        name="Architecture Design",
        description="Produce high/low-level design and diagrams for a system.",
        instructions=(
            "Identify system boundaries, major components, and their interactions. "
            "Prefer well-known patterns (layered architecture, ports & adapters) "
            "over novel ones unless justified. Always express the result as both "
            "prose and a Mermaid diagram."
        ),
        recommended_tools=["documentation_search"],
    ),
    "code_generation": Skill(
        name="Code Generation",
        description="Generate clean, idiomatic, well-commented source code.",
        instructions=(
            "Follow PEP8 (Python) / standard style (JS). Use type hints / "
            "PropTypes. Never hard-code secrets -- load from environment. "
            "Prefer small, single-responsibility functions. Add docstrings and "
            "comments for non-obvious logic and all security-relevant decisions."
        ),
        recommended_tools=["code_search", "documentation_search"],
    ),
    "api_design": Skill(
        name="API Design",
        description="Design REST API contracts.",
        instructions=(
            "Use resource-oriented URLs and correct HTTP verbs/status codes. "
            "Version the API (/api/v1). Validate all input with Pydantic models. "
            "Document auth requirements per endpoint."
        ),
        recommended_tools=["documentation_search"],
    ),
    "database_design": Skill(
        name="Database Design",
        description="Design normalized relational schemas.",
        instructions=(
            "Normalize to 3NF unless denormalization is explicitly justified. "
            "Define primary/foreign keys and indexes for frequently-queried "
            "columns. Prefer SQLite-compatible types for local portability."
        ),
        recommended_tools=["documentation_search"],
    ),
    "testing": Skill(
        name="Testing",
        description="Write comprehensive automated tests.",
        instructions=(
            "Cover happy paths and edge/failure cases. Use fixtures for setup. "
            "Prefer fast, isolated unit tests; add a thin layer of integration "
            "tests for critical flows (auth, payments)."
        ),
        recommended_tools=["code_search", "terminal_runner"],
    ),
    "documentation": Skill(
        name="Documentation",
        description="Write clear technical documentation.",
        instructions=(
            "Write for a developer seeing the project for the first time. Lead "
            "with what the project does and why, then how to run it, then "
            "internals. Keep examples copy-pasteable."
        ),
        recommended_tools=[],
    ),
    "security_review": Skill(
        name="Security Review",
        description="Perform OWASP-aligned security analysis.",
        instructions=(
            "Systematically check the OWASP Top 10. Flag hard-coded secrets, "
            "missing input validation, missing auth/authz checks, and missing "
            "rate limiting. Rate severity honestly (don't over- or under-state)."
        ),
        recommended_tools=["code_search", "documentation_search"],
    ),
    "deployment": Skill(
        name="Deployment",
        description="Produce containerization and CI/CD artifacts.",
        instructions=(
            "Use multi-stage Docker builds and a non-root user. Reference all "
            "secrets via environment variables / CI secrets, never literal "
            "values. Keep CI fast: lint + test on every push/PR."
        ),
        recommended_tools=["documentation_search"],
    ),
}


def get_skill(name: str) -> Skill:
    if name not in SKILLS:
        raise KeyError(f"Unknown skill '{name}'. Available: {list(SKILLS)}")
    return SKILLS[name]


def skills_for(names: List[str]) -> List[Skill]:
    return [get_skill(n) for n in names]
