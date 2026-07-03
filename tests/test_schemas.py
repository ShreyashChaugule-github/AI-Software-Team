"""Validate that the Pydantic schemas enforce the expected structure."""
import pytest
from pydantic import ValidationError

from models.schemas import CodeFile, ManagerOutput, TaskItem


def test_code_file_requires_path_and_content():
    cf = CodeFile(path="app/main.py", content="print('hi')")
    assert cf.language == "python"


def test_manager_output_validates_nested_task_items():
    output = ManagerOutput(
        project_name="food-delivery-app",
        summary="A food delivery platform.",
        functional_requirements=["User can order food"],
        non_functional_requirements=["System handles 1000 concurrent users"],
        user_stories=["As a user, I want to order food, so that I can eat"],
        task_breakdown=[
            TaskItem(task_id="t1", title="Design architecture", assigned_agent="architect", description="...", depends_on=[])
        ],
    )
    assert output.task_breakdown[0].assigned_agent == "architect"


def test_manager_output_rejects_missing_fields():
    with pytest.raises(ValidationError):
        ManagerOutput(project_name="x")  # missing required fields
