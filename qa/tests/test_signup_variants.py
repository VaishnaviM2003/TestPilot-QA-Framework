import csv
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
      - validation_error: either shows inline validation OR remains on signup/login page
    """
    bp = BasePage(driver, base_url)
    bp.open_path("/")
    # Navigate to Signup/Login
    driver.find_element(By.XPATH, "//a[contains(.,'Signup / Login')]").click()

    # Fill signup form (mini form on same page)
    driver.find_element(By.XPATH, "//input[@data-qa='signup-name']").clear()
    driver.find_element(By.XPATH, "//input[@data-qa='signup-name']").send_keys("Vaish QA")
    driver.find_element(By.XPATH, "//input[@data-qa='signup-email']").clear()
    driver.find_element(By.XPATH, "//input[@data-qa='signup-email']").send_keys(row["email"])
    driver.find_element(By.XPATH, "//button[@data-qa='signup-button']").click()

    expect = row["expect"]

    if expect == "validation_error":
        # Some runs (especially headless) don’t render a visible message; the HTML5 email constraint
        # just blocks navigation. Accept either:
        # 1) inline message OR 2) still on the signup/login page AND not on the account info page.
        inline = bp.find_optional(By.XPATH, "//*[contains(., 'valid email address')]", timeout=2)
        account_header = bp.find_optional(By.XPATH, "//*[contains(.,'Enter Account Information')]", timeout=2)
        still_on_login = "/login" in driver.current_url or "Signup" in driver.title or "Login" in driver.title
        assert inline is not None or (account_header is None and still_on_login), \
            "Expected email validation (inline message or no navigation) for invalid email"
        return

    if expect == "error_existing":
        msg = bp.find_optional(By.XPATH, "//*[contains(normalize-space(.), 'Email Address already exist')]", timeout=4)
        assert msg is not None, "Expected 'existing email' error banner"
        return

    if expect == "success":
        header = bp.find_optional(By.XPATH, "//*[contains(.,'Enter Account Information')]", timeout=6)
        assert header is not None, "Expected to reach the account info page for valid signup"
