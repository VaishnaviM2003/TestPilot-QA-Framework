from selenium.webdriver.common.by import By
from qa.pages.base_page import BasePage

class Page5(BasePage):
    URL = "https://automationexercise.com/login"
    def open(self):
        self.driver.get(self.URL)
