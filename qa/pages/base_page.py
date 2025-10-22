# qa/pages/base_page.py
from __future__ import annotations
from typing import Optional, Tuple
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.common.by import By
from agents.locators_agent import heal_find

Locator = Tuple[str, str]

class BasePage:
    """Unified Selenium base with waits, JS helpers, and self-healing locators."""

    def __init__(self, driver, base_url: str, timeout: int = 10):
        self.driver = driver
        self.base_url = base_url.rstrip("/")
        self.wait = WebDriverWait(driver, timeout)
        self.timeout = timeout

    # -------- navigation ----------
    def open_path(self, path: str = "/"):
        """Open a relative path from the base_url."""
        self.driver.get(self.base_url + path)

    # -------- waits ---------------
    def wait_visible(self, locator: Locator) -> WebElement:
        return self.wait.until(EC.visibility_of_element_located(locator))

    def wait_clickable(self, locator: Locator) -> WebElement:
        return self.wait.until(EC.element_to_be_clickable(locator))

    # -------- JS helpers ----------
    def js_click(self, element: WebElement):
        self.driver.execute_script("arguments[0].click();", element)

    def js_scroll_into_view(self, element: WebElement):
        self.driver.execute_script("arguments[0].scrollIntoView({block:'center'});", element)

    def scroll_to_bottom(self):
        self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")

    def scroll_to_top(self):
        self.driver.execute_script("window.scrollTo(0, 0);")

    # -------- healing & optional find -------
    def heal(self, logical_name: str, locator: Locator) -> Optional[WebElement]:
        """Use self-healing find for this page."""
        return heal_find(self.driver, self.__class__.__name__, logical_name, locator)

    def find_optional(self, by: str, value: str, timeout: int = 0) -> Optional[WebElement]:
        """
        Non-raising element probe.
          - if timeout > 0 → waits up to timeout seconds
          - else → single-shot find_elements()
        """
        try:
            if timeout > 0:
                return WebDriverWait(self.driver, timeout).until(
                    EC.presence_of_element_located((by, value))
                )
            elems = self.driver.find_elements(by, value)
            return elems[0] if elems else None
        except Exception:
            return None
