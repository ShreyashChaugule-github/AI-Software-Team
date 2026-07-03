"""Unit tests for tools/mcp_tools.py -- pure filesystem/logic tools, no LLM."""
import shutil

from config import BASE_DIR
from tools.mcp_tools import (
    ToolExecutionError,
    dependency_analyzer,
    directory_lister,
    documentation_search,
    file_reader,
    project_generator,
    terminal_runner,
)


def test_file_reader_reads_existing_file():
    result = file_reader("requirements.txt")
    assert result["ok"] is True
    assert "fastapi" in result["content"].lower()


def test_file_reader_missing_file():
    result = file_reader("does_not_exist.xyz")
    assert result["ok"] is False


def test_directory_lister_lists_agents_dir():
    result = directory_lister("agents")
    assert result["ok"] is True
    assert "manager.py" in result["entries"]


def test_project_generator_writes_files(tmp_path_factory):
    out_dir = "outputs/_test_run"
    files = [{"path": "hello.txt", "content": "hi"}]
    result = project_generator(out_dir, files)
    assert result["ok"] is True
    assert result["count"] == 1
    written_path = BASE_DIR / out_dir / "hello.txt"
    assert written_path.read_text() == "hi"
    shutil.rmtree(BASE_DIR / out_dir)  # cleanup


def test_dependency_analyzer_flags_unpinned():
    result = dependency_analyzer("fastapi\nuvicorn==0.30.0\n")
    assert result["unpinned_dependencies"] == ["fastapi"]


def test_documentation_search_returns_results():
    result = documentation_search("fastapi auth")
    assert result["ok"] is True
    assert result["results"]


def test_terminal_runner_is_simulated_not_real_execution():
    result = terminal_runner("pytest")
    assert result["simulated"] is True
    assert "passed" in result["output"]


def test_path_traversal_is_blocked():
    import pytest

    with pytest.raises(ToolExecutionError):
        file_reader("../../../../etc/passwd")
