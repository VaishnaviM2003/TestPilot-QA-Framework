import pytest
import os
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.common.exceptions import TimeoutException

# ✅ Optional: auto-manage ChromeDriver versions
try:
    from webdriver_manager.chrome import ChromeDriverManager
    _USE_WDM = True
except Exception:
    _USE_WDM = False

# ✅ Allure setup (optional but recommended)
try:
    import allure
    from allure_commons.types import AttachmentType
except Exception:
    allure = None
    AttachmentType = None


# -------------------------------------------------------------
# 1️⃣ Add Pytest option for --headless (so it can run in CI)
# -------------------------------------------------------------
def pytest_addoption(parser):
    parser.addoption(
        "--headless",
        action="store_true",
        default=False,
        help="Run browser in headless mode for CI or automation runs",
    )

    # NEW: base url for the site under test
    parser.addoption(
        "--base-url",
        action="store",
        default="https://automationexercise.com",
        help="Base URL of the website under test",
    )

    # NEW: page load timeout (seconds)
    parser.addoption(
        "--page-timeout",
        action="store",
        type=int,
        default=30,
        help="Max seconds to wait for a page load before forcing stop()",
    )

@pytest.fixture(scope="session")
def base_url(pytestconfig) -> str:
    """
    Base URL for the AUT (Application Under Test). Defaults to Automation Exercise.
    Override with: pytest --base-url=https://example.com
    """
    return pytestconfig.getoption("--base-url")


# (Optional) convenience: a fixture that navigates to base_url at test start
@pytest.fixture
def go_home(driver, base_url):
    """
    Simple helper to open the home page before a test.
    Usage: def test_x(go_home, driver): ...
    """
    driver.get(base_url)
    return base_url

# -------------------------------------------------------------
# 2️⃣ Driver fixture — Selenium 4+ compatible
# -------------------------------------------------------------
@pytest.fixture(scope="function")
def driver(request):
    """
    Create a fresh Chrome WebDriver for each test.
    Uses --headless if provided and attaches browser logs to Allure on failure.
    """
    headless = request.config.getoption("--headless")

    chrome_opts = Options()
    if headless:
        chrome_opts.add_argument("--headless=new")
        chrome_opts.add_argument("--no-sandbox")
        chrome_opts.add_argument("--disable-dev-shm-usage")
        chrome_opts.add_argument("--window-size=1920,1080")

    # General options
    chrome_opts.add_argument("--disable-gpu")
    chrome_opts.add_argument("--disable-extensions")
    chrome_opts.add_argument("--start-maximized")

    # Selenium 4 style capability
    chrome_opts.set_capability("goog:loggingPrefs", {"browser": "ALL"})

    if _USE_WDM:
        service = Service(ChromeDriverManager().install())
        drv = webdriver.Chrome(service=service, options=chrome_opts)
    else:
        drv = webdriver.Chrome(options=chrome_opts)

    drv.implicitly_wait(5)
    yield drv
    try:
        drv.quit()
    except Exception:
        pass


# -------------------------------------------------------------
# 3️⃣ Hookwrapper for attaching reports (Allure + screenshots)
# -------------------------------------------------------------
@pytest.hookimpl(hookwrapper=True, tryfirst=True)
def pytest_runtest_makereport(item, call):
    """
    Ensures other plugins (allure, pytest-bdd, skipping) get a real TestReport.
    We store the report on the item as rep_setup / rep_call / rep_teardown.
    """
    outcome = yield
    rep = outcome.get_result()
    setattr(item, "rep_" + rep.when, rep)


# -------------------------------------------------------------
# 4️⃣ Attach screenshots & browser logs on test failure
# -------------------------------------------------------------
@pytest.fixture(autouse=True)
def _attach_artifacts_on_fail(request):
    """
    Automatically attach screenshots and console logs to Allure if a Selenium
    test fails (only for tests marked @pytest.mark.selenium).
    """
    yield

    rep = getattr(request.node, "rep_call", None)
    if not rep or not rep.failed:
        return

    if not request.node.get_closest_marker("selenium"):
        return

    driver = None
    try:
        driver = request.getfixturevalue("driver")
    except Exception:
        driver = None

    if driver and allure:
        # Screenshot
        try:
            png = driver.get_screenshot_as_png()
            allure.attach(png, name="screenshot", attachment_type=AttachmentType.PNG)
        except Exception:
            pass

        # Console logs
        try:
            caps = getattr(driver, "capabilities", {}) or {}
            if str(caps.get("browserName", "")).lower() == "chrome":
                logs = driver.get_log("browser")
                txt = "\n".join([str(line) for line in logs])
                allure.attach(txt, name="browser.log", attachment_type=AttachmentType.TEXT)
        except Exception:
            pass

    # Local screenshot (for manual debugging even without Allure)
    if driver:
        try:
            os.makedirs("reports/screenshots", exist_ok=True)
            ts = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
            fname = f"reports/screenshots/{request.node.name}_{ts}.png"
            driver.save_screenshot(fname)
        except Exception:
            pass

# NEW: safe_get helper
@pytest.fixture
def safe_get(driver, request):
    """Navigate with a hard page-load timeout; on timeout, stop loading and continue."""
    def _go(url: str):
        try:
            driver.get(url)
        except TimeoutException:
            # Stop the current load and proceed; element waits will handle the rest
            try:
                driver.execute_script("window.stop();")
            except Exception:
                pass
    return _go