import sys
from pathlib import Path
import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))

@pytest.fixture
def driver():
    opts = Options()
    opts.add_argument("--headless=new")
    opts.add_argument("--window-size=1366,768")
    drv = webdriver.Chrome(options=opts)
    yield drv
    drv.quit()

@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()
    if rep.when == "call" and rep.failed:
        drv = item.funcargs.get("driver")
        if drv:
            folder = BASE_DIR / "screenshots"
            folder.mkdir(exist_ok=True)
            nama_file = item.name.replace("[", "_").replace("]", "") + ".png"
            drv.save_screenshot(str(folder / f"FAIL_{nama_file}"))
