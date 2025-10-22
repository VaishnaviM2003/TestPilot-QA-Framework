import pytest, requests
from selenium.webdriver.common.by import By

def is_broken(url: str) -> bool:
    try:
        r = requests.head(url, allow_redirects=True, timeout=10)
        return r.status_code >= 400
    except Exception:
        return True

def test_broken_links_on_home(driver, base_url):
    driver.get(base_url + "/")
    anchors = driver.find_elements(By.TAG_NAME, "a")
    # sample a subset to keep fast
    sample = anchors[:25]
    bad = []
    for a in sample:
        href = a.get_attribute("href")
        if href and href.startswith("http"):
            if is_broken(href):
                bad.append(href)
    # allow a few external 4xx; we just assert not "many"
    assert len(bad) <= 5
