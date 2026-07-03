"""
agents/database.py
===================
Database Agent: designs the SQLite schema, ER diagram (Mermaid), indexes,
relationships, and migration script.
"""
import json

from agents.base_agent import BaseAgent
from models.schemas import DatabaseOutput


class DatabaseAgent(BaseAgent):
    NAME = "Database"
    ROLE = "Database Architect"
    GOAL = (
        "Design a normalized SQLite schema (tables, columns, primary/foreign "
        "keys, indexes) that supports the required features, plus a Mermaid "
        "ER diagram."
    )
    TOOLS = ["documentation_search"]
    OUTPUT_SCHEMA = DatabaseOutput
    PROMPT_TEMPLATE = """
REQUIREMENTS:
{manager_output}

ARCHITECTURE COMPONENTS:
{components}

Produce:
1. tables: list of TableSchema (name, columns as "col_name TYPE" strings,
   primary_key, foreign_keys as "col -> other_table.col" strings)
2. schema_sql: complete, runnable SQLite CREATE TABLE statements (with
   indexes) as a single string
3. er_diagram_mermaid: a valid Mermaid 'erDiagram' string describing entities
   and relationships
"""

    def build_prompt(self, context):
        return self.PROMPT_TEMPLATE.format(
            manager_output=json.dumps(context["manager"], indent=2),
            components=json.dumps(context["architect"].get("components", []), indent=2),
        )
