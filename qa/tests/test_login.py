import pytest
from qa.pages.login_page import LoginPage

@pytest.mark.smoke
def test_login_negative_invalid_creds(driver, base_url):
    lp = LoginPage(driver, base_url)
    lp.open()
    lp.login("fake@example.com", "badpass")
    assert lp.is_login_error() is True
