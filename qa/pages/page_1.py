from selenium.webdriver.common.by import By
from qa.pages.base_page import BasePage

class Page1(BasePage):
    URL = "https://automationexercise.com"
    def open(self):
        self.driver.get(self.URL)
