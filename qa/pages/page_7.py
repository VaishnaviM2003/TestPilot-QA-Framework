from selenium.webdriver.common.by import By
from qa.pages.base_page import BasePage

class Page7(BasePage):
    URL = "https://automationexercise.com/api_list"
    def open(self):
        self.driver.get(self.URL)
