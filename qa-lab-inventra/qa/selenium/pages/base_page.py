"""BasePage - Pondasi Page Object Model (POM) Selenium dengan Explicit Wait."""

from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


class BasePage:
    def __init__(self, driver, timeout: int = 10):
        self.driver = driver
        self.wait = WebDriverWait(driver, timeout)

    def open(self, url: str):
        self.driver.get(url)

    def find_visible(self, locator):
        return self.wait.until(EC.visibility_of_element_located(locator))

    def type_text(self, locator, text: str):
        el = self.find_visible(locator)
        el.clear()
        if text != "":
            el.send_keys(text)

    def click(self, locator):
        self.wait.until(EC.element_to_be_clickable(locator)).click()

    def wait_for_non_empty_text(self, locator) -> str:
        def _has_text(drv):
            el = drv.find_element(*locator)
            txt = el.text.strip()
            return txt if txt else False

        return self.wait.until(_has_text)
