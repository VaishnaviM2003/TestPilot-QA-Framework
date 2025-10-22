# agents/analysis_agent.py
"""
Analysis Agent
--------------
Parses Allure results (JSON in reports/allure-results) and asks a local LLM
(Ollama) to classify failures, infer root causes, and recommend fixes.
Falls back to a rule-based heuristic if Ollama isn't reachable.
"""

from __future__ import annotations
import json
import os
import glob
import requests
from typing import Any, Dict, List, Optional, Tuple

# Change to any local model you pulled with `ollama pull`
MODEL_NAME = os.getenv("AGENT_MODEL", "llama3.1:8b")
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434/api/generate")

def _read_allure_results(results_dir: str) -> List[Dict[str, Any]]:
    """Collect Allure test-result JSON blobs (skip categories/environment)."""
    patterns = [
        os.path.join(results_dir, "*-result.json"),
        os.path.join(results_dir, "*-test-result.json"),  # compatibility
    ]
    out: List[Dict[str, Any]] = []
    for pat in patterns:
        for fp in glob.glob(pat):
            try:
                with open(fp, "r", encoding="utf-8") as f:
                    out.append(json.load(f))
            except Exception:
                pass
    return out

def _summarize_one(result: Dict[str, Any]) -> Dict[str, Any]:
    """Extract key fields for the LLM (status, name, message, trace, labels)."""
    name = result.get("name") or result.get("fullName") or "unknown"
    status = result.get("status", "unknown")
    status_details = result.get("statusDetails") or {}
    message = status_details.get("message") or ""
    trace = status_details.get("trace") or ""
    labels = {l.get("name"): l.get("value") for l in result.get("labels", []) if isinstance(l, dict)}
    steps = result.get("steps") or []
    step_notes = []
    for s in steps[:8]:  # keep prompt small
        sname = s.get("name", "")
        sstatus = s.get("status", "")
        sdetails = s.get("statusDetails", {}) or {}
        step_notes.append(f"- {sname} [{sstatus}] {sdetails.get('message','')}".strip())
    return {
        "name": name,
        "status": status,
        "message": message,
        "trace": trace,
        "labels": labels,
        "step_notes": step_notes,
    }

def _build_prompt(failures: List[Dict[str, Any]]) -> str:
    """Create a compact but rich prompt for the model."""
    lines = [
        "You are a senior QA + SDET assistant.",
        "Given failed Selenium/pytest tests (Allure extract), do the following:",
        "1) Classify cause: {locator, timing/wait, site-change, environment/network, data, flakiness, other}.",
        "2) Root cause rationale (1-2 sentences).",
        "3) Concrete fix suggestions (bullet list).",
        "4) If flakiness likely, propose stabilization tactics.",
        "",
        "Output JSON list with objects:",
        '{ "test": str, "cause": str, "rationale": str, "fixes": [str], "flaky": bool }',
        "",
        "Failed tests:",
    ]
    for f in failures:
        lines.append(f'- TEST: "{f["name"]}" | status={f["status"]}')
        if f["message"]:
            lines.append(f'  message: {f["message"][:400]}')
        if f["trace"]:
            lines.append(f'  trace: {f["trace"][:600]}')
        if f["step_notes"]:
            lines.append("  steps:")
            for s in f["step_notes"]:
                lines.append(f"    {s[:200]}")
    lines.append("\nReturn ONLY the JSON list.")
    return "\n".join(lines)

def _ask_ollama(prompt: str, timeout: int = 60) -> Optional[str]:
    """Call the local Ollama server. Returns the full generated text or None."""
    try:
        resp = requests.post(
            OLLAMA_URL,
            json={"model": MODEL_NAME, "prompt": prompt, "stream": False},
            timeout=timeout,
        )
        if resp.status_code == 200:
            data = resp.json()
            return data.get("response")
    except Exception:
        return None
    return None

def _fallback_heuristic(failures: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """If no LLM, do a simple rule-based guess."""
    results = []
    for f in failures:
        msg = (f.get("message") or "" + " " + f.get("trace") or "").lower()
        cause = "other"
        if "no such element" in msg or "stale element reference" in msg:
            cause = "locator"
        elif "timeout" in msg or "timed out" in msg:
            cause = "timing/wait"
        elif "net::" in msg or "connection" in msg:
            cause = "environment/network"
        fixes = []
        if cause == "locator":
            fixes = ["Verify selector stability", "Prefer data-* or test-id", "Wait for visibility before click"]
        elif cause == "timing/wait":
            fixes = ["Use WebDriverWait with expected_conditions", "Avoid fixed sleeps", "Wait for network/DOM idle"]
        elif cause == "environment/network":
            fixes = ["Retry-once logic", "Increase read timeout", "Check VPN/proxy"]
        else:
            fixes = ["Capture screenshot/console logs", "Re-run to check flakiness"]
        results.append({
            "test": f.get("name", "unknown"),
            "cause": cause,
            "rationale": "Heuristic classification based on error text.",
            "fixes": fixes,
            "flaky": cause in {"timing/wait", "environment/network"},
        })
    return results

def analyze_allure_results(results_dir: str = "reports/allure-results") -> Dict[str, Any]:
    """
    Main entry: returns structured analysis { summary, items }.
    """
    raw = _read_allure_results(results_dir)
    failures = [ _summarize_one(r) for r in raw if r.get("status") == "failed" ]
    summary = {
        "total": len(raw),
        "failed": len(failures),
        "passed": sum(1 for r in raw if r.get("status") == "passed"),
        "skipped": sum(1 for r in raw if r.get("status") == "skipped"),
    }
    if not failures:
        return {"summary": summary, "items": []}

    prompt = _build_prompt(failures)
    llm_text = _ask_ollama(prompt)
    items: List[Dict[str, Any]]
    if llm_text:
        try:
            items = json.loads(llm_text)
        except Exception:
            # Model returned non-JSON; fall back
            items = _fallback_heuristic(failures)
    else:
        items = _fallback_heuristic(failures)

    return {"summary": summary, "items": items}
