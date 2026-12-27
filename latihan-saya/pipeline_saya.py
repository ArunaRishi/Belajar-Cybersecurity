import shutil
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LAB_DIR = ROOT.parent / "qa-lab-inventra"
VENV_PY = str(LAB_DIR / ".venv" / "Scripts" / "python.exe")
NEWMAN = str(LAB_DIR / "qa" / "api" / "node_modules" / ".bin" / "newman.cmd")
K6 = str(LAB_DIR / ".tools" / "k6" / "k6.exe")
NPX = shutil.which("npx.cmd") or "npx.cmd"

# Cek dulu apakah server Inventra Lab (Tab 1) menyala di port 8000
try:
    urllib.request.urlopen("http://127.0.0.1:8000/api/health", timeout=2)
except Exception:
    print("[STOP] Server Inventra Lab di port 8000 belum menyala!")
    print("       Nyalakan dulu di Tab 1: python backend\\server.py")
    sys.exit(1)

GATES = [
    ("Stage 1A - Semgrep Unit Test Rule", ["semgrep", "--metrics=off", "--test", "--config", "rules/anti-sqli.yaml", "rules/anti-sqli.py"], ROOT),
    ("Stage 1B - Semgrep SAST Gate", ["semgrep", "scan", "--metrics=off", "--error", "--config", "rules/anti-sqli.yaml", "app"], ROOT),
    ("Stage 1C - Trivy CVE & Secret Gate", ["trivy", "fs", "--scanners", "vuln,secret", "--severity", "HIGH,CRITICAL", "--skip-dirs", "playwright_saya/node_modules", "--skip-dirs", "playwright_saya/.auth", "--exit-code", "1", "."], ROOT),
    ("Stage 1D - Trivy Dockerfile Gate", ["trivy", "config", "--skip-dirs", "playwright_saya/node_modules", "--exit-code", "1", "."], ROOT),
    ("Stage 2A - Newman API Regression", [NEWMAN, "run", "api_saya/koleksi_saya.json", "-e", "api_saya/env_lokal.json"], ROOT),
    ("Stage 2B - Playwright Modern E2E", [NPX, "playwright", "test"], ROOT / "playwright_saya"),
    ("Stage 2C - Selenium POM + CSV", [VENV_PY, "-m", "pytest", "selenium_pom/test_form_item.py", "-q"], ROOT),
    ("Stage 3A - Grafana k6 Load SLA", [K6, "run", "k6_saya/uji_beban.js"], ROOT),
]

hasil = []
t_all = time.perf_counter()
print("=== PIPELINE CI/CD MANDIRI SAYA (FAIL-FAST 3 TAHAP) ===\n")

for nama, cmd, cwd in GATES:
    print(f"[RUN ] {nama}")
    t0 = time.perf_counter()
    p = subprocess.run(cmd, cwd=str(cwd))
    dur = time.perf_counter() - t0
    hasil.append((nama, p.returncode, dur))
    status = "PASS" if p.returncode == 0 else "FAIL"
    print(f"[{status}] {nama} (exit={p.returncode}, {dur:.1f}s)\n")
    if p.returncode != 0:
        print(f"!!! FAIL-FAST: Pipeline berhenti otomatis karena '{nama}' GAGAL !!!")
        break

total = time.perf_counter() - t_all
print("\n=== SCORECARD PIPELINE ANDA ===")
for nama, kode, dur in hasil:
    print(f"  [{'PASS' if kode == 0 else 'FAIL'}] {nama:<36} | exit={kode} | {dur:>5.1f}s")
print(f"\nTotal durasi: {total:.1f}s")
if any(h[1] != 0 for h in hasil):
    print("VERDICT: BLOCKED (Perbaiki gate yang merah sebelum merge!)")
    sys.exit(1)
print("VERDICT: GO-LIVE READY (8/8 Quality Gate LULUS 100%!)")
