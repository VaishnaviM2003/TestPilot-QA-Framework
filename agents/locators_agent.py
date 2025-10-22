# agents/locators_agent.py
"""
Self-healing find() for Selenium.
- Try primary locator
- If it fails, try ranked fallbacks (css/xpath/text/neighbor heuristics)
- If a fallback works, persist it to disk for future runs
No external APIs.
"""
from __future__ import annotations
import json, os, time
from typing import Tuple, List, Optional
from selenium.webdriver.common.by import By
from selenium.common.exceptions import NoSuchElementException

HEALING_DB = "qa/.healing/locators.json"

def _load_db() -> dict:
    os.makedirs(os.path.dirname(HEALING_DB), exist_ok=True)
    if os.path.exists(HEALING_DB):
        try:
            return json.load(open(HEALING_DB, "r", encoding="utf-8"))
        except Exception:
            return {}
    return {}

def _save_db(db: dict) -> None:
    os.makedirs(os.path.dirname(HEALING_DB), exist_ok=True)
    tmp = HEALING_DB + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(db, f, indent=2, ensure_ascii=False)
    os.replace(tmp, HEALING_DB)

def _key(page_name: str, logical_name: str) -> str:
    return f"{page_name}::{logical_name}"

def remember_locator(page_name: str, logical_name: str, by: str, value: str):
    db = _load_db()
    db[_key(page_name, logical_name)] = {"by": by, "value": value, "ts": int(time.time())}
    _save_db(db)

def known_locator(page_name: str, logical_name: str) -> Optional[Tuple[str, str]]:
    db = _load_db()
    rec = db.get(_key(page_name, logical_name))
    if rec:
        return rec["by"], rec["value"]
    return None

def fallbacks(value: str) -> List[Tuple[str, str]]:
    """
    Very small heuristic set. Add more patterns if needed.
    """
    cands: List[Tuple[str, str]] = []
    if value.startswith("//"):
        # try similar xpath tweaks
        cands.append((By.XPATH, value.replace("@class='", "contains(@class,'").replace("']", "')")))
    if "=" in value and ("@" not in value):
        # text contains
        cands.append((By.XPATH, f"//*[contains(normalize-space(.), '{value}')]"))
    # guess a CSS when an id looks present
    if value and value.isascii() and " " not in value and value.isidentifier():
        cands.append((By.CSS_SELECTOR, f"#{value}"))
    return cands

def heal_find(driver, page_name: str, logical_name: str, primary: Tuple[str,str]):
    """
    Try (1) known healed locator, (2) primary, (3) fallbacks.
    Persist a successful candidate.
    """
    # 1) Known healed locator
    known = known_locator(page_name, logical_name)
    if known:
        by, val = known
        try:
            return driver.find_element(by, val)
        except Exception:
            pass  # fall through

    # 2) Primary
    by, val = primary
    try:
        el = driver.find_element(by, val)
        return el
    except Exception:
        pass

    # 3) Fallbacks
    for f_by, f_val in fallbacks(val):
        try:
            el = driver.find_element(f_by, f_val)
            remember_locator(page_name, logical_name, f_by, f_val)
            return el
        except Exception:
            continue

    # Give up
    raise NoSuchElementException(f"Self-healing failed for {page_name}.{logical_name} @ {primary}")
