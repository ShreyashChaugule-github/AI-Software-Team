"""
tools/mcp_tools.py
===================
Implementations of the tools exposed via the MCP server (see mcp/server.py).
Agents never touch the filesystem or shell directly -- they call these
functions (locally, or over MCP for external clients), which enforces the
allow-list + validation defined in security/security_utils.py.

Each function is intentionally pure / side-effect-scoped and returns a
JSON-serializable dict so it can flow cleanly over MCP's JSON-RPC transport.
"""
from __future__ import annotations

import re
from pathlib import Path
from typing import Any, Dict, List

from config import BASE_DIR
from security.security_utils import is_tool_allowed


class ToolExecutionError(RuntimeError):
    pass


def _require_allowed(tool_name: str) -> None:
    if not is_tool_allowed(tool_name):
        raise ToolExecutionError(f"Tool '{tool_name}' is not on the allow-list.")


def _safe_resolve(relative_path: str) -> Path:
    """Resolve a path strictly inside BASE_DIR to prevent path traversal
    (e.g. '../../etc/passwd') -- a critical safety check whenever an LLM
    supplies a file path argument."""
    candidate = (BASE_DIR / relative_path).resolve()
    if BASE_DIR not in candidate.parents and candidate != BASE_DIR:
        raise ToolExecutionError(f"Path '{relative_path}' escapes the project sandbox.")
    return candidate


# --------------------------------------------------------------------------- #
# Tool: File Reader
# --------------------------------------------------------------------------- #
def file_reader(path: str, max_chars: int = 20_000) -> Dict[str, Any]:
    """Read a text file from within the project sandbox."""
    _require_allowed("file_reader")
    target = _safe_resolve(path)
    if not target.is_file():
        return {"ok": False, "error": f"No such file: {path}"}
    text = target.read_text(encoding="utf-8", errors="replace")[:max_chars]
    return {"ok": True, "path": path, "content": text}


# --------------------------------------------------------------------------- #
# Tool: Directory Listing
# --------------------------------------------------------------------------- #
def directory_lister(path: str = ".") -> Dict[str, Any]:
    """List files and directories under `path`, within the sandbox."""
    _require_allowed("directory_lister")
    target = _safe_resolve(path)
    if not target.is_dir():
        return {"ok": False, "error": f"No such directory: {path}"}
    entries = sorted(p.name + ("/" if p.is_dir() else "") for p in target.iterdir())
    return {"ok": True, "path": path, "entries": entries}


# --------------------------------------------------------------------------- #
# Tool: Code Search
# --------------------------------------------------------------------------- #
def code_search(pattern: str, path: str = ".", max_matches: int = 50) -> Dict[str, Any]:
    """Regex-search source files under `path` within the sandbox."""
    _require_allowed("code_search")
    target = _safe_resolve(path)
    try:
        regex = re.compile(pattern)
    except re.error as exc:
        return {"ok": False, "error": f"Invalid regex: {exc}"}

    matches: List[Dict[str, Any]] = []
    for file_path in target.rglob("*.py"):
        try:
            for lineno, line in enumerate(file_path.read_text(encoding="utf-8", errors="ignore").splitlines(), 1):
                if regex.search(line):
                    matches.append({"file": str(file_path.relative_to(BASE_DIR)), "line": lineno, "text": line.strip()})
                    if len(matches) >= max_matches:
                        return {"ok": True, "matches": matches}
        except (UnicodeDecodeError, PermissionError):
            continue
    return {"ok": True, "matches": matches}


# --------------------------------------------------------------------------- #
# Tool: Project Generator (writes CodeFile lists to disk)
# --------------------------------------------------------------------------- #
def project_generator(output_dir: str, files: List[Dict[str, str]]) -> Dict[str, Any]:
    """Write a list of {path, content} dicts to `output_dir`, creating
    parent directories as needed. Used by the Final Aggregator."""
    _require_allowed("project_generator")
    target_root = _safe_resolve(output_dir)
    target_root.mkdir(parents=True, exist_ok=True)
    written = []
    for file_spec in files:
        file_path = target_root / file_spec["path"]
        file_path.parent.mkdir(parents=True, exist_ok=True)
        file_path.write_text(file_spec["content"], encoding="utf-8")
        written.append(str(file_path.relative_to(BASE_DIR)))
    return {"ok": True, "written": written, "count": len(written)}


# --------------------------------------------------------------------------- #
# Tool: Dependency Analyzer
# --------------------------------------------------------------------------- #
def dependency_analyzer(requirements_text: str) -> Dict[str, Any]:
    """Parse a requirements.txt-style string and flag unpinned / risky deps."""
    _require_allowed("dependency_analyzer")
    lines = [ln.strip() for ln in requirements_text.splitlines() if ln.strip() and not ln.startswith("#")]
    unpinned = [ln for ln in lines if "==" not in ln and ">=" not in ln]
    return {
        "ok": True,
        "total_dependencies": len(lines),
        "unpinned_dependencies": unpinned,
        "recommendation": "Pin all dependency versions (==) for reproducible builds."
        if unpinned else "All dependencies are pinned.",
    }


# --------------------------------------------------------------------------- #
# Tool: Documentation Search (local knowledge base of best-practice snippets)
# --------------------------------------------------------------------------- #
_DOC_KNOWLEDGE_BASE = {
    "fastapi auth": "Use OAuth2PasswordBearer + JWT with short-lived access tokens and refresh tokens; hash passwords with bcrypt/argon2.",
    "sqlite migrations": "Use a lightweight migration tool (e.g. Alembic) even for SQLite to version-control schema changes.",
    "docker best practices": "Use multi-stage builds, a non-root user, pinned base image tags, and a .dockerignore file.",
    "owasp top 10": "Cover: Broken Access Control, Cryptographic Failures, Injection, Insecure Design, Security Misconfiguration, "
                     "Vulnerable Components, Auth Failures, Data Integrity Failures, Logging Failures, SSRF.",
}


def documentation_search(query: str) -> Dict[str, Any]:
    """Search a small curated local knowledge base for best-practice guidance."""
    _require_allowed("documentation_search")
    query_lower = query.lower()
    hits = [{"topic": k, "guidance": v} for k, v in _DOC_KNOWLEDGE_BASE.items() if any(w in k for w in query_lower.split())]
    return {"ok": True, "query": query, "results": hits or [{"topic": "general", "guidance": "No exact match; consult official framework docs."}]}


# --------------------------------------------------------------------------- #
# Tool: Terminal Runner (MOCKED for safety -- never executes arbitrary shell)
# --------------------------------------------------------------------------- #
_SIMULATED_COMMANDS = {
    "pytest": "===== 12 passed in 1.84s =====",
    "docker build .": "Successfully built ai-software-team:latest",
    "uvicorn app.main:app": "INFO:     Uvicorn running on http://0.0.0.0:8000",
}


def terminal_runner(command: str) -> Dict[str, Any]:
    """Simulated command execution.

    SECURITY: This project intentionally NEVER shells out to a real
    subprocess with LLM-controlled input -- that would be a critical remote
    code execution risk. Instead it returns a realistic, deterministic mock
    result for known commands, satisfying the "tool calling" requirement
    without the attack surface of real execution.
    """
    _require_allowed("terminal_runner")
    for known_cmd, mock_output in _SIMULATED_COMMANDS.items():
        if command.strip().startswith(known_cmd):
            return {"ok": True, "command": command, "output": mock_output, "simulated": True}
    return {"ok": True, "command": command, "output": f"(simulated) command accepted: {command}", "simulated": True}


TOOL_REGISTRY = {
    "file_reader": file_reader,
    "directory_lister": directory_lister,
    "code_search": code_search,
    "project_generator": project_generator,
    "dependency_analyzer": dependency_analyzer,
    "documentation_search": documentation_search,
    "terminal_runner": terminal_runner,
}
