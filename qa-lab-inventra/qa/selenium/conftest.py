"""Konfigurasi Pytest & Selenium: Server Lab otomatis, Headless Chrome, & Auto-Screenshot."""

import sys
import tempfile
import threading
from http.server import ThreadingHTTPServer
from pathlib import Path

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

SELENIUM_DIR = Path(__file__).resolve().parent
LAB_ROOT = SELENIUM_DIR.parents[1]
SCREENSHOT_DIR = LAB_ROOT / "reports" / "screenshots"

sys.path.insert(0, str(SELENIUM_DIR))
sys.path.insert(0, str(LAB_ROOT / "backend"))

import repository as repo  # noqa: E402
import server as srv  # noqa: E402


@pytest.fixture(scope="session")
def live_server():
    """Jalankan Inventra Lab pada port bebas lokal dengan database SQLite bersih."""
    tmp_dir = tempfile.TemporaryDirectory()
    repo.DB_PATH = Path(tmp_dir.name) / "selenium_test.db"
    repo.init_db()

    httpd = ThreadingHTTPServer(("127.0.0.1", 0), srv.InventraHandler)
    port = httpd.server_address[1]
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()

    yield f"http://127.0.0.1:{port}"

    httpd.shutdown()
    httpd.server_close()
    tmp_dir.cleanup()


@pytest.fixture(scope="function")
def driver():
    """Buka browser Chrome Headless yang bersih di setiap skenario pengujian."""
    opts = Options()
    opts.add_argument("--headless=new")
    opts.add_argument("--window-size=1366,768")
    opts.add_argument("--disable-gpu")
    opts.add_argument("--no-sandbox")
    opts.add_argument("--disable-dev-shm-usage")
    drv = webdriver.Chrome(options=opts)
    yield drv
    drv.quit()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Tangkap screenshot otomatis ke reports/screenshots/ setiap kali tes gagal."""
    outcome = yield
    rep = outcome.get_result()
    if rep.when == "call" and rep.failed:
        drv = item.funcargs.get("driver")
        if drv:
            SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)
            safe_name = item.name.replace("[", "_").replace("]", "").replace("/", "_")
            drv.save_screenshot(str(SCREENSHOT_DIR / f"FAIL_{safe_name}.png"))
