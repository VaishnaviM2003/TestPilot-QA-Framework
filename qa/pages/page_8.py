from selenium.webdriver.common.by import By
from qa.pages.base_page import BasePage

class Page8(BasePage):
    URL = "https://automationexercise.com/contact_us"
    def open(self):
        self.driver.get(self.URL)
