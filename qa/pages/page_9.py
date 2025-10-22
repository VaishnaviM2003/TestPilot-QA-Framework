from selenium.webdriver.common.by import By
from qa.pages.base_page import BasePage

class Page9(BasePage):
    URL = "https://automationexercise.com/#slider-carousel"
    def open(self):
        self.driver.get(self.URL)
