# agents/crawler_agent.py
"""
Simple site crawler + generator
Used by coordinator.py when --crawl flag is passed.
No API keys needed, uses Selenium to discover links and auto-build stubs.
"""

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from urllib.parse import urljoin, urlparse
import time

def crawl(base_url: str, max_pages: int = 10, headless: bool = True):
    """
    Crawl up to `max_pages` from base_url and collect internal page URLs.
    """
    opts = Options()
    if headless:
        opts.add_argument("--headless")
        opts.add_argument("--disable-gpu")
    opts.add_argument("--no-sandbox")
    opts.add_argument("--window-size=1920,1080")

    driver = webdriver.Chrome(options=opts)
    driver.get(base_url)
    visited = set()
    to_visit = [base_url]
    discovered = []

    while to_visit and len(discovered) < max_pages:
        url = to_visit.pop(0)
        if url in visited:
            continue
        visited.add(url)
        try:
            driver.get(url)
            time.sleep(1)
            links = driver.find_elements(By.TAG_NAME, "a")
            for a in links:
                href = a.get_attribute("href")
                if href and href.startswith(base_url):
                    if href not in visited and href not in to_visit:
                        to_visit.append(href)
            discovered.append(url)
        except Exception as e:
            print(f"⚠️ Error visiting {url}: {e}")
            continue

    driver.quit()
    print(f"✅ Crawled {len(discovered)} pages from {base_url}")
    return discovered


def generate(pages, base_url, out_dir="qa"):
    """
    Generates skeleton Page Object & test stubs for discovered pages.
    """
    from pathlib import Path
    out_pages = Path(out_dir) / "pages"
    out_pages.mkdir(parents=True, exist_ok=True)
    created = []

    for i, url in enumerate(pages):
        name = f"page_{i+1}"
        page_file = out_pages / f"{name}.py"
        if not page_file.exists():
            content = f'''from selenium.webdriver.common.by import By
from qa.pages.base_page import BasePage

class {name.title().replace("_", "")}(BasePage):
    URL = "{url}"
    def open(self):
        self.driver.get(self.URL)
'''
            page_file.write_text(content, encoding="utf-8")
            created.append(str(page_file))

    print(f"🧩 Generated {len(created)} POM stubs")
    return {"created": created, "skipped": []}
