# agents/coordinator.py
"""
Coordinator agent
- Runs static "analysis" (counts / suggestions) with no external LLM or API keys.
- Optional --crawl uses Selenium to discover pages and generates POM stubs.
- With --apply, writes datasets to qa/tests/data and scaffolds pytest tests into qa/tests.
- Saves the whole run output as JSON (default: agents/run_report.json).

Usage examples:
  python -m agents.coordinator
  python -m agents.coordinator --apply
  python -m agents.coordinator --crawl --base-url https://automationexercise.com --max-pages 10 --apply
  python -m agents.coordinator --crawl --base-url https://automationexercise.com --max-pages 10 --apply --out agents/my_run.json --quiet
"""

from __future__ import annotations
import argparse
import json
from pathlib import Path
from typing import Any, Dict, List

# --- local “analysis” imports (no network, no API keys) ----------------------
try:
    from .analysis_agent import analyze_project
    from .test_design_agent import propose_tests
except Exception:
    def analyze_project() -> Dict[str, Any]:
        return {
            "summary": {"total": 0, "passed": 0, "failed": 0, "skipped": 0},
            "items": [],
        }

    def propose_tests() -> Dict[str, Any]:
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

# optional crawler (used only if --crawl passed)
try:
    from .crawler_agent import crawl, generate as generate_from_crawl
except Exception:
    crawl = None
    generate_from_crawl = None

ROOT = Path.cwd()
QA_DIR = ROOT / "qa"
TESTS_DIR = QA_DIR / "tests"
DATA_DIR = TESTS_DIR / "data"
AGENTS_DIR = ROOT / "agents"


def ensure_dirs():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    AGENTS_DIR.mkdir(parents=True, exist_ok=True)


def write_csv(dataset: Dict[str, Any], force: bool = False) -> Path:
    """
    dataset = {"name": str, "columns": [..], "rows": [[..], ..]}
    Writes qa/tests/data/<name>.csv
    """
    ensure_dirs()
    name = dataset["name"].strip().lower().replace(" ", "_")
    path = DATA_DIR / f"{name}.csv"
    if path.exists() and not force:
        return path
    cols = dataset.get("columns", [])
    rows = dataset.get("rows", [])
    lines = [",".join(cols)]
    for r in rows:
        lines.append(",".join(str(x) for x in r))
    path.write_text("\n".join(lines), encoding="utf-8")
    return path


def scaffold_test_for_signup_variants(force: bool = False) -> Path:
    """
    Creates qa/tests/test_signup_variants.py that consumes qa/tests/data/signup_variants.csv.
    Idempotent unless --force is passed.
    """
    ensure_dirs()
    path = TESTS_DIR / "test_signup_variants.py"
    if path.exists() and not force:
        return path

    content = r'''import csv
import os
import pytest
from selenium.webdriver.common.by import By
from qa.pages.base_page import BasePage

def read_csv(rel_path: str):
    path = os.path.join(os.getcwd(), rel_path)
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        return list(reader)

cases = read_csv("qa/tests/data/signup_variants.csv")

@pytest.mark.selenium
@pytest.mark.parametrize("row", cases, ids=[f"{r['email']}->{r['expect']}" for r in cases])
def test_signup_variants(driver, base_url, row):
    """
    Data-driven signup flow:
      - success: reaches 'Enter Account Information'
      - error_existing: shows 'Email Address already exist'
      - validation_error: stays on page with 'valid email' message
    """
    bp = BasePage(driver, base_url)
    bp.open_path("/")
    driver.find_element(By.XPATH, "//a[contains(.,'Signup / Login')]").click()

    driver.find_element(By.XPATH, "//input[@data-qa='signup-name']").clear()
    driver.find_element(By.XPATH, "//input[@data-qa='signup-name']").send_keys("Vaish QA")
    driver.find_element(By.XPATH, "//input[@data-qa='signup-email']").clear()
    driver.find_element(By.XPATH, "//input[@data-qa='signup-email']").send_keys(row["email"])
    driver.find_element(By.XPATH, "//button[@data-qa='signup-button']").click()

    expect = row["expect"]
    if expect == "validation_error":
        err = bp.find_optional(By.XPATH, "//*[contains(normalize-space(.), 'valid email address')]")
        assert err is not None, "Expected validation message for invalid email"
        return

    if expect == "error_existing":
        msg = bp.find_optional(By.XPATH, "//*[contains(normalize-space(.), 'Email Address already exist')]")
        assert msg is not None, "Expected 'existing email' error banner"
        return

    if expect == "success":
        header = bp.find_optional(By.XPATH, "//*[contains(.,'Enter Account Information')]")
        assert header is not None, "Expected to reach the account info page for valid signup"
'''
    path.write_text(content, encoding="utf-8")
    return path


def scaffold_test_for_search(force: bool = False) -> Path:
    """
    Creates qa/tests/test_search_customer.py using our resilient ProductsPage.
    """
    ensure_dirs()
    path = TESTS_DIR / "test_search_customer.py"
    if path.exists() and not force:
        return path

    content = r'''from qa.pages.products_page import ProductsPage

def test_product_search_basic(driver, base_url):
    pp = ProductsPage(driver, base_url)
    pp.open()
    pp.search("shirt")
    assert pp.result_count() > 0
'''
    path.write_text(content, encoding="utf-8")
    return path


def apply_changes(suggestions: Dict[str, Any], force: bool = False) -> Dict[str, List[str]]:
    """
    Writes datasets & scaffolds tests for known suggestion types.
    Returns a summary of created/updated files.
    """
    created, skipped = [], []

    # datasets
    for ds in suggestions.get("data_sets", []):
        p = DATA_DIR / f"{ds['name'].strip().lower().replace(' ', '_')}.csv"
        if p.exists() and not force:
            skipped.append(str(p))
        else:
            out = write_csv(ds, force=force)
            created.append(str(out))

    # tests (example: always scaffold signup_variants and search_basic)
    t1 = TESTS_DIR / "test_signup_variants.py"
    (created if (not t1.exists() or force) else skipped).append(
        str(scaffold_test_for_signup_variants(force=force))
    )

    t2 = TESTS_DIR / "test_search_customer.py"
    (created if (not t2.exists() or force) else skipped).append(
        str(scaffold_test_for_search(force=force))
    )

    return {"created_or_updated": created, "skipped_existing": skipped}


def save_json(result: Dict[str, Any], out_path: Path) -> Path:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(result, indent=2), encoding="utf-8")
    return out_path


def main():
    parser = argparse.ArgumentParser(description="Run coordinator agent")
    parser.add_argument("--apply", action="store_true", help="Write datasets & scaffold tests based on suggestions")
    parser.add_argument("--force", action="store_true", help="Overwrite existing files when used with --apply")

    # crawling & generation
    parser.add_argument("--crawl", action="store_true", help="Use crawler agent to discover pages")
    parser.add_argument("--base-url", type=str, default="https://automationexercise.com", help="Base URL to crawl")
    parser.add_argument("--max-pages", type=int, default=10, help="Max pages to discover when crawling")
    parser.add_argument("--headless", action="store_true", help="Run crawler headless")

    # output controls
    default_out = Path(__file__).parent / "run_report.json"
    parser.add_argument("--out", type=str, default=str(default_out), help="Path to save JSON output")
    parser.add_argument("--quiet", action="store_true", help="Do not print the full JSON to stdout")

    args = parser.parse_args()

    # analysis & suggestions (local, deterministic)
    analysis = analyze_project()
    suggestions = propose_tests()

    result: Dict[str, Any] = {
        "analysis": analysis,
        "suggestions": suggestions,
    }

    # optional crawling + generation
    if args.crawl:
        if crawl is None or generate_from_crawl is None:
            raise RuntimeError("crawler_agent not available. Ensure agents/crawler_agent.py exists.")
        print(f"🌐 Crawling up to {args.max_pages} pages from {args.base_url} ...")
        pages = crawl(base_url=args.base_url, max_pages=args.max_pages, headless=args.headless)
        result["crawl"] = {"discovered": len(pages)}
        print("🧩 Generating POM + test stubs ...")
        gen = generate_from_crawl(pages, base_url=args.base_url, out_dir="qa")
        result["generate"] = gen

    # optional apply
    if args.apply:
        summary = apply_changes(suggestions, force=args.force)
        result["apply"] = summary

    # save JSON
    ensure_dirs()
    out_path = save_json(result, Path(args.out))

    # console output
    if not args.quiet:
        print(json.dumps(result, indent=2))
    print(f"📝 Saved run report to: {out_path.resolve()}")

if __name__ == "__main__":
    main()
