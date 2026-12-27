"""LoginPage - Page Object untuk halaman /login."""

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

from pages.base_page import BasePage


class LoginPage(BasePage):
    USERNAME_INPUT = (By.CSS_SELECTOR, '[data-testid="input-username"]')
    PASSWORD_INPUT = (By.CSS_SELECTOR, '[data-testid="input-password"]')
    LOGIN_BTN = (By.CSS_SELECTOR, '[data-testid="btn-login"]')
    DASHBOARD_TITLE = (By.CSS_SELECTOR, '[data-testid="dashboard-title"]')

    def login(self, base_url: str, username: str, password: str):
        self.open(f"{base_url}/login")
        self.type_text(self.USERNAME_INPUT, username)
        self.type_text(self.PASSWORD_INPUT, password)
        self.click(self.LOGIN_BTN)
        self.wait.until(EC.visibility_of_element_located(self.DASHBOARD_TITLE))
