"""ItemFormPage - Page Object untuk halaman Tambah Item (/items/new)."""

from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class ItemFormPage(BasePage):
    NAME_INPUT = (By.CSS_SELECTOR, '[data-testid="input-nama"]')
    SKU_INPUT = (By.CSS_SELECTOR, '[data-testid="input-sku"]')
    STOCK_INPUT = (By.CSS_SELECTOR, '[data-testid="input-stok"]')
    SUBMIT_BTN = (By.CSS_SELECTOR, '[data-testid="btn-simpan"]')
    ALERT_BOX = (By.CSS_SELECTOR, '[data-testid="alert"]')

    def open_form(self, base_url: str):
        self.open(f"{base_url}/items/new")
        self.find_visible(self.NAME_INPUT)

    def submit_item(self, name: str, sku: str, stock: str) -> str:
        self.type_text(self.NAME_INPUT, name)
        self.type_text(self.SKU_INPUT, sku)
        self.type_text(self.STOCK_INPUT, stock)
        self.click(self.SUBMIT_BTN)
        return self.wait_for_non_empty_text(self.ALERT_BOX)
