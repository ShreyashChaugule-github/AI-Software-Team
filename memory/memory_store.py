"""
memory/memory_store.py
=======================
Implements the "Memory" concept required by the capstone in two layers:

1. Working memory (ProjectContext, in models/schemas.py): passed directly
   between agents within a single run so each agent can see prior agents'
   structured outputs.

2. Long-term memory (this module): every completed run is persisted to a
   local JSON store (memory/store/history.json) so that:
       - future runs can be listed/inspected (`python main.py history`)
       - the Manager agent can be given a short digest of past similar
         projects to inform its task breakdown (few-shot grounding)
   No external database or vector-store service (and therefore no extra
   API key) is required -- this keeps the platform trivially deployable.
"""
from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from config import MEMORY_DIR

HISTORY_FILE = MEMORY_DIR / "history.json"


class MemoryStore:
    """Lightweight JSON-file-backed long-term memory for past project runs."""

    def __init__(self, path: Path = HISTORY_FILE) -> None:
        self.path = path
        if not self.path.exists():
            self.path.write_text("[]", encoding="utf-8")

    def _read(self) -> List[Dict[str, Any]]:
        try:
            return json.loads(self.path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, FileNotFoundError):
            return []

    def _write(self, records: List[Dict[str, Any]]) -> None:
        self.path.write_text(json.dumps(records, indent=2), encoding="utf-8")

    def save_run(self, user_request: str, project_name: str, output_dir: str,
                 summary: str) -> str:
        """Persist a completed pipeline run and return its run_id."""
        run_id = str(uuid.uuid4())[:8]
        records = self._read()
        records.append({
            "run_id": run_id,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "user_request": user_request,
            "project_name": project_name,
            "output_dir": output_dir,
            "summary": summary,
        })
        self._write(records)
        return run_id

    def recent(self, limit: int = 5) -> List[Dict[str, Any]]:
        """Return the most recent runs, newest first."""
        return list(reversed(self._read()))[:limit]

    def find_similar(self, user_request: str, limit: int = 3) -> List[Dict[str, Any]]:
        """Very lightweight keyword-overlap similarity search over past
        requests -- enough to give the Manager agent useful grounding
        without requiring an embeddings API / vector DB / extra API key."""
        request_words = set(user_request.lower().split())
        scored = []
        for record in self._read():
            past_words = set(record["user_request"].lower().split())
            overlap = len(request_words & past_words)
            if overlap > 0:
                scored.append((overlap, record))
        scored.sort(key=lambda pair: pair[0], reverse=True)
        return [record for _, record in scored[:limit]]

    def memory_digest(self, user_request: str) -> str:
        """Human-readable digest injected into the Manager agent's prompt,
        giving it grounded awareness of related past runs (long-term
        memory recall)."""
        similar = self.find_similar(user_request)
        if not similar:
            return "No related past projects found in memory."
        lines = ["Related past projects from memory:"]
        for record in similar:
            lines.append(f"- '{record['project_name']}': {record['summary']}")
        return "\n".join(lines)


_default_store: Optional[MemoryStore] = None


def get_memory_store() -> MemoryStore:
    global _default_store
    if _default_store is None:
        _default_store = MemoryStore()
    return _default_store
