# qa/pages/login_page.py
# Covers: locators, xpath, web element methods, basic navigation.
from selenium.webdriver.common.by import By
from .base_page import BasePage

class LoginPage(BasePage):
    # top navbar 'Signup / Login' link
    SIGNUP_LOGIN = (By.XPATH, "//a[@href='/login']")
    LOGIN_EMAIL = (By.XPATH, "//input[@data-qa='login-email']")
    LOGIN_PASSWORD = (By.XPATH, "//input[@data-qa='login-password']")
    LOGIN_BUTTON = (By.XPATH, "//button[@data-qa='login-button']")
    LOGIN_ERROR = (By.XPATH, "//p[contains(.,'Your email or password is incorrect!')]")
    LOGOUT_LINK = (By.XPATH, "//a[@href='/logout']")

    def open(self):
        self.open_path("/")
        self.wait_clickable(self.SIGNUP_LOGIN).click()

    def login(self, email: str, password: str):
        self.wait_visible(self.LOGIN_EMAIL).clear()
        self.driver.find_element(*self.LOGIN_EMAIL).send_keys(email)
        self.driver.find_element(*self.LOGIN_PASSWORD).clear()
        self.driver.find_element(*self.LOGIN_PASSWORD).send_keys(password)
        self.driver.find_element(*self.LOGIN_BUTTON).click()

    def is_login_error(self) -> bool:
        return len(self.driver.find_elements(*self.LOGIN_ERROR)) > 0

    def is_logged_in(self) -> bool:
        return len(self.driver.find_elements(*self.LOGOUT_LINK)) > 0
