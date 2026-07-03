"""
config.py
=========
Central configuration for the AI Software Engineering Team platform.

SECURITY NOTE:
    The Gemini API key is NEVER hard-coded. It is loaded exclusively from the
    environment (via a local, git-ignored .env file in development, or real
    environment variables in production/CI/Docker). This prevents secrets
    from ever being committed to source control or exposed in logs.
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv

# Load variables from a local .env file if present. In production (Docker,
# CI, cloud), real environment variables are used instead and this is a no-op.
load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
OUTPUTS_DIR = BASE_DIR / "outputs"
DIAGRAMS_DIR = BASE_DIR / "diagrams"
MEMORY_DIR = BASE_DIR / "memory" / "store"

OUTPUTS_DIR.mkdir(exist_ok=True)
DIAGRAMS_DIR.mkdir(exist_ok=True)
MEMORY_DIR.mkdir(parents=True, exist_ok=True)


def _get_required(name: str) -> str:
    """Fetch a required environment variable or raise a clear, actionable error."""
    value = os.getenv(name)
    if not value:
        raise EnvironmentError(
            f"Missing required environment variable '{name}'.\n"
            f"Create a .env file (see .env.example) or export it in your shell:\n"
            f"    export {name}=your_value_here"
        )
    return value


@dataclass(frozen=True)
class Settings:
    """
    Immutable application settings, populated from environment variables.

    Required:
        GOOGLE_API_KEY: API key for Google Gemini (https://aistudio.google.com/apikey).
                         This is the ONLY external API key this project needs.

    Optional (sensible defaults provided):
        GEMINI_MODEL:        Which Gemini model to use for agent reasoning.
        DATABASE_URL:        SQLite connection string used by generated projects
                              AND by this platform's own run-history memory.
                              Defaults to a local file -> no external DB server
                              or DB credentials are ever required.
        MAX_TOKENS:          Cap on tokens per agent LLM call.
        REQUEST_TIMEOUT:     Seconds before an LLM call is aborted.
        RATE_LIMIT_PER_MIN:  Simple client-side throttle for LLM calls.
    """

    google_api_key: str = field(default_factory=lambda: _get_required("GOOGLE_API_KEY"))
    gemini_model: str = field(default_factory=lambda: os.getenv("GEMINI_MODEL", "gemini-2.0-flash"))
    database_url: str = field(
        default_factory=lambda: os.getenv("DATABASE_URL", f"sqlite:///{BASE_DIR / 'app.db'}")
    )
    max_tokens: int = field(default_factory=lambda: int(os.getenv("MAX_TOKENS", "8192")))
    request_timeout: int = field(default_factory=lambda: int(os.getenv("REQUEST_TIMEOUT", "120")))
    rate_limit_per_min: int = field(default_factory=lambda: int(os.getenv("RATE_LIMIT_PER_MIN", "30")))
    log_level: str = field(default_factory=lambda: os.getenv("LOG_LEVEL", "INFO"))


def get_settings() -> Settings:
    """Lazily construct Settings so import of this module never fails at
    import-time (only when settings are actually needed, e.g. main.py)."""
    return Settings()
