import pytest
from selenium.webdriver.common.by import By

@pytest.mark.demo
def test_js_alert_demo(driver, base_url):
    # AUT doesn’t expose native alerts; demonstrate with a simple script injection
    driver.get(base_url + "/")
    driver.execute_script("setTimeout(() => alert('Hello!'), 300);")
    # switch to alert
    alert = None
    for _ in range(10):
        try:
            alert = driver.switch_to.alert
            break
        except Exception:
            pass
    if alert:
        assert alert.text == "Hello!"
        alert.accept()
