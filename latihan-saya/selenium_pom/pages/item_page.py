from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

class BasePage:
    def __init__(self, driver, timeout=10):
        self.driver = driver
        self.wait = WebDriverWait(driver, timeout)

    def open(self, url):
        self.driver.get(url)

    def type_text(self, locator, text):
        el = self.wait.until(EC.visibility_of_element_located(locator))
        el.clear()
        if text != "":
            el.send_keys(text)

    def click(self, locator):
        self.wait.until(EC.element_to_be_clickable(locator)).click()

class LoginPage(BasePage):
    USERNAME = (By.CSS_SELECTOR, '[data-testid="input-username"]')
    PASSWORD = (By.CSS_SELECTOR, '[data-testid="input-password"]')
    BTN_LOGIN = (By.CSS_SELECTOR, '[data-testid="btn-login"]')
    DASHBOARD = (By.CSS_SELECTOR, '[data-testid="dashboard-title"]')

    def login(self, base_url, username, password):
        self.open(f"{base_url}/login")
        self.type_text(self.USERNAME, username)
        self.type_text(self.PASSWORD, password)
        self.click(self.BTN_LOGIN)
        self.wait.until(EC.visibility_of_element_located(self.DASHBOARD))

class ItemFormPage(BasePage):
    NAMA = (By.CSS_SELECTOR, '[data-testid="input-nama"]')
    SKU = (By.CSS_SELECTOR, '[data-testid="input-sku"]')
    STOK = (By.CSS_SELECTOR, '[data-testid="input-stok"]')
    BTN_SIMPAN = (By.CSS_SELECTOR, '[data-testid="btn-simpan"]')
    ALERT = (By.CSS_SELECTOR, '[data-testid="alert"]')

    def open_form(self, base_url):
        self.open(f"{base_url}/items/new")
        self.wait.until(EC.visibility_of_element_located(self.NAMA))

    def submit_item(self, nama, sku, stok):
        self.type_text(self.NAMA, nama)
        self.type_text(self.SKU, sku)
        self.type_text(self.STOK, stok)
        self.click(self.BTN_SIMPAN)
        el = self.wait.until(EC.visibility_of_element_located(self.ALERT))
        return el.text.strip()
