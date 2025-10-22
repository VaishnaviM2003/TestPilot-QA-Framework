from selenium.webdriver.common.by import By
from qa.pages.base_page import BasePage

class Page3(BasePage):
    URL = "https://automationexercise.com/products"
    def open(self):
        self.driver.get(self.URL)
