import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# 1. Buka Google Chrome secara terlihat di layar
driver = webdriver.Chrome()
wait = WebDriverWait(driver, 10)  # Explicit Wait maks 10 detik

try:
    # 2. Buka halaman Login & ketik akun qa_staff
    driver.get("http://127.0.0.1:8000/login")
    wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, '[data-testid="input-username"]'))).send_keys("qa_staff")
    driver.find_element(By.CSS_SELECTOR, '[data-testid="input-password"]').send_keys("StaffLab123!")
    driver.find_element(By.CSS_SELECTOR, '[data-testid="btn-login"]').click()

    # 3. Tunggu sampai halaman Dashboard benar-benar muncul
    judul = wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, '[data-testid="dashboard-title"]')))
    print("[OK] Login berhasil! Halaman sekarang:", judul.text)

    # 4. Pindah ke Form Tambah Item & isi form secara otomatis
    driver.get("http://127.0.0.1:8000/items/new")
    sku_unik = f"INV-LAT-{int(time.time())}"
    wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, '[data-testid="input-nama"]'))).send_keys("Mouse Latihan Selenium")
    driver.find_element(By.CSS_SELECTOR, '[data-testid="input-sku"]').send_keys(sku_unik)
    driver.find_element(By.CSS_SELECTOR, '[data-testid="input-stok"]').send_keys("15")
    driver.find_element(By.CSS_SELECTOR, '[data-testid="btn-simpan"]').click()

    # 5. Tunggu pesan sukses muncul & verifikasi otomatis dengan assert
    alert_el = wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, '[data-testid="alert"]')))
    pesan = alert_el.text.strip()
    print("[OK] Pesan dari browser:", pesan)
    assert "Data item berhasil disimpan" in pesan, f"Gagal! Pesan aktual: {pesan}"

    # 6. Simpan screenshot & beri jeda 3 detik khusus agar mata Anda sempat melihat layar Chrome
    driver.save_screenshot("bukti_selenium.png")
    print("[OK] Screenshot tersimpan di: bukti_selenium.png")
    time.sleep(3)
finally:
    driver.quit()
    print("[SELESAI] Browser Chrome ditutup dengan rapi.")
