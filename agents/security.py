"""
agents/security.py
===================
Security Agent: performs an OWASP-style review of the generated backend
and frontend code, flags issues, and produces recommendations. This is
where the "Security Features" capstone requirement is most directly
demonstrated -- combined with security/security_utils.py used platform-wide.
"""
import json

from agents.base_agent import BaseAgent
from models.schemas import SecurityOutput
from security.security_utils import scan_for_secrets


class SecurityAgent(BaseAgent):
    NAME = "Security"
    ROLE = "Application Security Engineer"
    GOAL = (
        "Review the generated backend and frontend code for OWASP Top 10 "
        "risks, hard-coded secrets, missing input validation, missing rate "
        "limiting, and weak auth/authorization -- then produce concrete "
        "recommendations."
    )
    TOOLS = ["code_search", "documentation_search"]
    OUTPUT_SCHEMA = SecurityOutput
    PROMPT_TEMPLATE = """
BACKEND CODE (path -> content, truncated):
{backend_code}

STATIC SECRET-SCAN RESULTS (independently computed, ground truth -- use these,
do not contradict them):
{secret_scan}

Produce:
1. findings: list of SecurityFinding (category, severity: low|medium|high|critical,
   description, recommendation) -- cover injection, broken auth, sensitive
   data exposure, security misconfiguration, and any hard-coded-secret
   findings surfaced by the static scan above
2. owasp_checklist: dict mapping each OWASP Top 10 (2021) category name to a
   short status string (e.g. "Addressed via parameterized queries" or
   "NOT addressed -- add rate limiting")
3. recommendations: list of prioritized, actionable next steps
"""

    def build_prompt(self, context):
        backend_files = context["backend"].get("files", [])
        combined_code = "\n\n".join(f"# {f['path']}\n{f['content'][:2000]}" for f in backend_files)
        scan_results = {f["path"]: scan_for_secrets(f["content"]).findings for f in backend_files}
        scan_results = {k: v for k, v in scan_results.items() if v}  # only non-empty
        return self.PROMPT_TEMPLATE.format(
            backend_code=combined_code[:12000],
            secret_scan=json.dumps(scan_results, indent=2) or "No hard-coded secrets detected.",
        )
