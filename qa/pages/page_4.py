from selenium.webdriver.common.by import By
from qa.pages.base_page import BasePage

class Page4(BasePage):
    URL = "https://automationexercise.com/view_cart"
    def open(self):
        self.driver.get(self.URL)
