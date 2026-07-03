"""
api/server.py
==============
Optional FastAPI wrapper around the multi-agent pipeline, so the platform
itself is consumable as a service (not just a CLI) -- fulfilling the
"FastAPI" tech-stack line item and "Deployability" requirement at the
platform level (distinct from the FastAPI *code* the Backend agent
generates for the user's requested project).

Run:
    uvicorn api.server:app --reload
"""
from __future__ import annotations

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from config import get_settings
from orchestrator import run_pipeline
from security.security_utils import InputValidationError

app = FastAPI(
    title="AI Software Engineering Team",
    description="Multi-agent platform that turns a natural-language requirement into a full software project.",
    version="1.0.0",
)


class GenerateRequest(BaseModel):
    description: str = Field(..., min_length=1, max_length=4000, description="Natural-language software requirement")


class GenerateResponse(BaseModel):
    project_name: str
    output_directory: str
    files_written: int
    summary: str


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/generate", response_model=GenerateResponse)
def generate(request: GenerateRequest) -> GenerateResponse:
    """Run the full agent pipeline synchronously and return where the
    generated project was written. For long-running production use, wrap
    this in a background task queue instead of a blocking request."""
    try:
        settings = get_settings()
        result = run_pipeline(request.description, settings, console=None)
    except InputValidationError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:  # pragma: no cover - top-level safety net
        raise HTTPException(status_code=500, detail=f"Pipeline failed: {exc}") from exc
    return GenerateResponse(**result.model_dump())
