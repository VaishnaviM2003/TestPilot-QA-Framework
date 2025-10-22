# qa/tests/test_login.py
import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from qa.pages.login_page import LoginPage


@pytest.mark.smoke
@pytest.mark.selenium
def test_login_negative_invalid_creds(driver, base_url):
    """
    Negative login: use bogus creds, expect the inline error
    'Your email or password is incorrect!' to appear.
    Test is resilient for CI (explicit wait on the banner).
    """
    lp = LoginPage(driver, base_url)
    lp.open()
    lp.login("fake@example.com", "badpass")

    # Error banner that appears on invalid login at automationexercise.com
    ERROR_BANNER = (By.XPATH, "//*[contains(normalize-space(.), 'Your email or password is incorrect!')]")

    # Wait up to 10s for the banner (avoid hanging on slow CI).
    WebDriverWait(driver, 10).until(
        EC.visibility_of_element_located(ERROR_BANNER),
        message="Expected invalid-credentials error banner to appear",
    )

    # Final assertion (defensive)
    assert driver.find_elements(*ERROR_BANNER), "Error banner not found after invalid credentials"

