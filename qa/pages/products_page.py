# qa/pages/products_page.py
# Demonstrates handling multiple elements & simple search flow.
from selenium.webdriver.common.by import By
from .base_page import BasePage

class ProductsPage(BasePage):
    PRODUCTS_LINK = (By.XPATH, "//a[@href='/products']")
    SEARCH_INPUT = (By.ID, "search_product")
    SEARCH_BUTTON = (By.ID, "submit_search")
    PRODUCT_CARD = (By.XPATH, "//div[@class='single-products']")

    def open(self):
        self.open_path("/")
        self.wait_clickable(self.PRODUCTS_LINK).click()

    def search(self, keyword: str):
        self.wait_visible(self.SEARCH_INPUT).clear()
        self.driver.find_element(*self.SEARCH_INPUT).send_keys(keyword)
        self.driver.find_element(*self.SEARCH_BUTTON).click()

    def result_count(self) -> int:
        return len(self.driver.find_elements(*self.PRODUCT_CARD))
