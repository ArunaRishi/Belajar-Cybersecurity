import csv
import time
from pathlib import Path
import pytest
from pages.item_page import LoginPage, ItemFormPage

BASE_URL = "http://127.0.0.1:8000"
CSV_FILE = Path(__file__).resolve().parent / "data" / "kasus_item.csv"

def baca_csv():
    with CSV_FILE.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))

@pytest.mark.parametrize("kasus", baca_csv(), ids=lambda k: f"{k['case_id']}_{k['kategori']}")
def test_form_item_ddt(driver, kasus):
    LoginPage(driver).login(BASE_URL, "qa_staff", "StaffLab123!")

    sku = f"INV-POM-{int(time.time())}" if kasus["sku"] == "AUTO_UNIK" else kasus["sku"]
    form = ItemFormPage(driver)
    form.open_form(BASE_URL)
    pesan_aktual = form.submit_item(kasus["nama"], sku, kasus["stok"])

    assert kasus["pesan_harapan"] in pesan_aktual, (
        f"Harapan: '{kasus['pesan_harapan']}' | Aktual: '{pesan_aktual}'"
    )
