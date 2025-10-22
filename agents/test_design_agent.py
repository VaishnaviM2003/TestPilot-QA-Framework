# agents/test_design_agent.py
"""
Test Design Agent
-----------------
Given context (routes, page objects, bug history, or metrics), proposes:
- additional test ideas,
- edge cases,
- data-driven matrices,
- flaky-areas watchlist.

Uses local Ollama; falls back to lightweight heuristics.
"""

from __future__ import annotations
import os
import json
import requests
from typing import Any, Dict, List, Optional

MODEL_NAME = os.getenv("AGENT_MODEL", "llama3.1:8b")
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434/api/generate")

def _ask_ollama(prompt: str, timeout: int = 60) -> Optional[str]:
    try:
        r = requests.post(
            OLLAMA_URL,
            json={"model": MODEL_NAME, "prompt": prompt, "stream": False},
            timeout=timeout,
        )
        if r.status_code == 200:
            return r.json().get("response")
    except Exception:
        return None
    return None

def suggest_tests(app_context: Dict[str, Any]) -> Dict[str, Any]:
    """
    app_context: {
      "base_url": str,
      "pages": ["Home","Products","Cart","Signup","Login",...],
      "known_risks": ["network timeouts","dynamic overlays",...],
      "recent_failures": [{"test":..., "cause":...}, ...]   # optional
    }
    """
    base_url = app_context.get("base_url", "https://automationexercise.com")
    pages = app_context.get("pages", [])
    risks = app_context.get("known_risks", [])
    failures = app_context.get("recent_failures", [])

    prompt = f"""
You are a senior test designer. Propose additional Selenium pytest tests
for the site: {base_url}

Pages available: {pages}
Known risks: {risks}
Recent failures (if any): {failures}

Return JSON with keys:
- "scenarios": [ "short title - goal", ... ] (8-12 items)
- "edge_cases": [str]
- "data_sets": [ {{"name": str, "columns": [str], "rows": [[...]]}} ]
- "watchlist": [ "area prone to flakiness and why", ... ]
Return ONLY JSON.
    """.strip()

    txt = _ask_ollama(prompt)
    if txt:
        try:
            return json.loads(txt)
        except Exception:
            pass

    # Fallback deterministic suggestions
    return {
        "scenarios": [
            "Search with special chars - verify sanitization",
            "Add to cart from hover overlay - overlay stability",
            "Signup with existing email - error banner",
            "Checkout as guest - mandatory fields validation",
            "Filter by category + price - combined filters",
            "Pagination on products page - next/prev logic",
        ],
        "edge_cases": [
            "Very long names/addresses in forms",
            "Unicode input in search/login",
            "Network-throttled loading for images",
        ],
        "data_sets": [
            {
                "name": "signup_variants",
                "columns": ["email", "password", "expect"],
                "rows": [
                    ["valid+1@example.com", "StrongP@ss1", "success"],
                    ["existing@example.com", "StrongP@ss1", "error_existing"],
                    ["bad", "short", "validation_error"],
                ],
            }
        ],
        "watchlist": [
            "Dynamic modals on Products page (hover overlays can be flaky)",
            "3rd-party CDNs for images (timeouts in headless CI)",
        ],
    }
