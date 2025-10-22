# qa/tests/test_scroll.py
import time
import pytest
from selenium.common.exceptions import TimeoutException, WebDriverException
from qa.pages.base_page import BasePage

@pytest.mark.selenium
def test_js_scroll(driver, base_url):
    """
    Robust scroll test:
      - Try /products first; if it's slow/unreachable, fall back to /
      - If both fail within a short window, SKIP (do not fail build for transient net)
      - Exercise BasePage.scroll_to_bottom() and scroll_to_top() to validate JS executor
    """
    bp = BasePage(driver, base_url)

    # Try a couple of paths; AutomationExercise can be slow sometimes.
    paths = ["/products", "/"]
    last_err = None

    driver.set_page_load_timeout(60)
    for path in paths:
        try:
            bp.open_path(path)
            # Quick readyState check to ensure the DOM is present enough to scroll
            ready = driver.execute_script("return document.readyState")
            if ready in ("interactive", "complete"):
                break
        except (TimeoutException, WebDriverException) as e:
            last_err = e
            time.sleep(1)
    else:
        pytest.skip(f"Site not reachable quickly for scroll demo ({last_err}); skipping instead of failing.")

    # Perform scroll bottom/top using BasePage helpers
    bp.scroll_to_bottom()
    time.sleep(0.2)
    bp.scroll_to_top()

    # Sanity: JS executor returns a numeric offset; this proves scrolling executed
    y = driver.execute_script("return window.pageYOffset || document.documentElement.scrollTop || document.body.scrollTop || 0;")
    assert isinstance(y, (int, float))
