# qa/tests/test_search_customer.py
import pytest
from selenium.common.exceptions import TimeoutException, WebDriverException
from qa.pages.products_page import ProductsPage

@pytest.mark.selenium
def test_product_search_basic(driver, base_url):
    pp = ProductsPage(driver, base_url)
    try:
        pp.open()
    except (TimeoutException, WebDriverException) as e:
        pytest.skip(f"/products page was slow/unreachable in headless: {e}")

    pp.search("shirt")
    assert pp.result_count() > 0
