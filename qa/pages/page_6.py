from selenium.webdriver.common.by import By
from qa.pages.base_page import BasePage

class Page6(BasePage):
    URL = "https://automationexercise.com/test_cases"
    def open(self):
        self.driver.get(self.URL)
