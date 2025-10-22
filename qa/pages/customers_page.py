# qa/pages/customers_page.py
# Uses radio, checkboxes, dropdowns (Select), JS scrolling; maps to "Signup" flow.
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select
from .base_page import BasePage

class CustomersPage(BasePage):
    SIGNUP_NAME = (By.XPATH, "//input[@data-qa='signup-name']")
    SIGNUP_EMAIL = (By.XPATH, "//input[@data-qa='signup-email']")
    SIGNUP_BUTTON = (By.XPATH, "//button[@data-qa='signup-button']")

    TITLE_MRS = (By.ID, "id_gender2")
    PASSWORD = (By.ID, "password")
    DAY = (By.ID, "days")
    MONTH = (By.ID, "months")
    YEAR = (By.ID, "years")
    NEWSLETTER = (By.ID, "newsletter")
    OPTIN = (By.ID, "optin")

    FIRST_NAME = (By.ID, "first_name")
    LAST_NAME = (By.ID, "last_name")
    COMPANY = (By.ID, "company")
    ADDRESS1 = (By.ID, "address1")
    COUNTRY = (By.ID, "country")
    STATE = (By.ID, "state")
    CITY = (By.ID, "city")
    ZIP = (By.ID, "zipcode")
    MOBILE = (By.ID, "mobile_number")

    CREATE_ACCOUNT = (By.XPATH, "//button[@data-qa='create-account']")
    ACCOUNT_CREATED = (By.XPATH, "//h2[@data-qa='account-created']")

    def open_signup(self):
        self.open_path("/")
        self.wait_clickable((By.XPATH, "//a[@href='/login']")).click()

    def submit_signup_email(self, name: str, email: str):
        self.wait_visible(self.SIGNUP_NAME).send_keys(name)
        self.driver.find_element(*self.SIGNUP_EMAIL).send_keys(email)
        self.driver.find_element(*self.SIGNUP_BUTTON).click()

    def fill_details_and_create(self, password: str, first: str, last: str, address: str, mobile: str):
        self.wait_clickable(self.TITLE_MRS).click()                     # radio
        self.driver.find_element(*self.PASSWORD).send_keys(password)

        Select(self.driver.find_element(*self.DAY)).select_by_value("10")
        Select(self.driver.find_element(*self.MONTH)).select_by_visible_text("May")
        Select(self.driver.find_element(*self.YEAR)).select_by_value("1996")

        self.driver.find_element(*self.NEWSLETTER).click()              # checkbox
        self.driver.find_element(*self.OPTIN).click()                   # checkbox

        self.driver.find_element(*self.FIRST_NAME).send_keys(first)
        self.driver.find_element(*self.LAST_NAME).send_keys(last)
        self.driver.find_element(*self.ADDRESS1).send_keys(address)
        Select(self.driver.find_element(*self.COUNTRY)).select_by_visible_text("India")
        self.driver.find_element(*self.STATE).send_keys("TN")
        self.driver.find_element(*self.CITY).send_keys("Chennai")
        self.driver.find_element(*self.ZIP).send_keys("600001")
        self.driver.find_element(*self.MOBILE).send_keys(mobile)

        self.js_scroll_into_view(self.driver.find_element(*self.CREATE_ACCOUNT))
        self.driver.find_element(*self.CREATE_ACCOUNT).click()

    def is_created(self) -> bool:
        return len(self.driver.find_elements(*self.ACCOUNT_CREATED)) > 0
