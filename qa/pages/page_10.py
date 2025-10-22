from selenium.webdriver.common.by import By
from qa.pages.base_page import BasePage

class Page10(BasePage):
    URL = "https://automationexercise.com/#Women"
    def open(self):
        self.driver.get(self.URL)
