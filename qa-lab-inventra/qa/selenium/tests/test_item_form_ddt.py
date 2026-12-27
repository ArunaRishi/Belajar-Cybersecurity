"""Data-Driven Testing (DDT) Form Tambah Item menggunakan CSV + POM Selenium."""

import csv
from pathlib import Path

import pytest

from pages.item_form_page import ItemFormPage
from pages.login_page import LoginPage

CSV_PATH = Path(__file__).resolve().parents[1] / "data" / "item_test_cases.csv"


def load_test_cases():
    with CSV_PATH.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


@pytest.mark.parametrize(
    "case",
    load_test_cases(),
    ids=lambda c: f"{c['case_id']}_{c['category']}",
)
def test_create_item_data_driven(driver, live_server, case):
    login_page = LoginPage(driver)
    login_page.login(live_server, "qa_staff", "StaffLab123!")

    form_page = ItemFormPage(driver)
    form_page.open_form(live_server)
    actual_msg = form_page.submit_item(case["name"], case["sku"], case["stock"])

    assert case["expected_msg"] in actual_msg, (
        f"[{case['case_id']}] Harapan: '{case['expected_msg']}', "
        f"Aktual di browser: '{actual_msg}'"
    )
