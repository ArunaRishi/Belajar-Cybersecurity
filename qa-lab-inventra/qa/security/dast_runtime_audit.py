"""Inventra Lab - Modul 4: Automated DAST & Business Logic Security Audit.

Menguji 4 aspek keamanan runtime saat aplikasi menyala:
1. HTTP Security Headers (CSP, X-Frame-Options, X-Content-Type-Options, Referrer-Policy)
2. Authentication Gate (akses tanpa token wajib 401)
3. IDOR / BOLA (staff2 tidak boleh membaca order milik staff1 -> wajib 403)
4. RBAC / BFLA (staff tidak boleh approve order meski tombol UI disembunyikan -> wajib 403)
"""

import json
import sys
import tempfile
import threading
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "backend"))

import repository as repo  # noqa: E402
import server as srv  # noqa: E402


def http_request(base_url: str, method: str, path: str, token: str = "", body: dict | None = None):
    data = json.dumps(body).encode("utf-8") if body is not None else None
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(f"{base_url}{path}", data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=5) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
            return resp.status, dict(resp.headers.items()), raw
    except urllib.error.HTTPError as err:
        raw = err.read().decode("utf-8", errors="replace")
        return err.code, dict(err.headers.items()), raw


def login(base_url: str, username: str, password: str) -> str:
    status, _, raw = http_request(
        base_url, "POST", "/api/auth/login", body={"username": username, "password": password}
    )
    if status != 200:
        raise RuntimeError(f"Login gagal untuk {username}: HTTP {status} {raw}")
    return json.loads(raw)["access_token"]


def main() -> int:
    # Gunakan database SQLite sementara agar pengujian selalu bersih dan tidak merusak DB utama
    tmp_dir = tempfile.TemporaryDirectory()
    repo.DB_PATH = Path(tmp_dir.name) / "dast_audit.db"
    repo.init_db()

    httpd = ThreadingHTTPServer(("127.0.0.1", 0), srv.InventraHandler)
    port = httpd.server_address[1]
    base_url = f"http://127.0.0.1:{port}"
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()

    failures = []

    try:
        print(f"=== INVENTRA LAB DAST & RUNTIME AUDIT ({base_url}) ===\n")

        # 1. Passive Security Headers Audit (seperti OWASP ZAP Baseline)
        required_headers = [
            "Content-Security-Policy",
            "X-Frame-Options",
            "X-Content-Type-Options",
            "Referrer-Policy",
        ]
        status, headers, _ = http_request(base_url, "GET", "/login")
        lower_headers = {k.lower(): v for k, v in headers.items()}
        missing = [h for h in required_headers if h.lower() not in lower_headers]
        if missing:
            failures.append("CHECK 1 (Security Headers)")
            print(f"[FAIL] CHECK 1 - HTTP Security Headers (GET /login -> HTTP {status})")
            print(f"       Header yang HILANG: {', '.join(missing)}")
        else:
            print(f"[PASS] CHECK 1 - HTTP Security Headers lengkap (GET /login -> HTTP {status})")
            for h in required_headers:
                print(f"       {h}: {lower_headers[h.lower()]}")

        # Persiapkan akun & order milik qa_staff
        staff1_token = login(base_url, "qa_staff", "StaffLab123!")
        staff2_token = login(base_url, "qa_staff2", "StaffLab456!")
        manager_token = login(base_url, "qa_manager", "ManagerLab123!")

        c_status, _, c_raw = http_request(
            base_url,
            "POST",
            "/api/orders",
            token=staff1_token,
            body={"sku": "INV-LT-001", "qty": 2, "note": "RAHASIA: Pengadaan tim Finance Q1"},
        )
        order = json.loads(c_raw)
        order_id = order["id"]
        print(f"\n[SETUP] qa_staff membuat Order #{order_id} (HTTP {c_status}, status={order['status']})\n")

        # 2. Authentication Gate (tanpa token wajib 401)
        s_unauth, _, r_unauth = http_request(base_url, "GET", f"/api/orders/{order_id}")
        if s_unauth == 401:
            print(f"[PASS] CHECK 2 - Akses tanpa token ditolak (HTTP {s_unauth}: {r_unauth})")
        else:
            failures.append("CHECK 2 (Unauthenticated Gate)")
            print(f"[FAIL] CHECK 2 - Seharusnya HTTP 401, tetapi dapat HTTP {s_unauth}")

        # 3. IDOR / Broken Object Level Authorization (OWASP A01)
        s_idor, _, r_idor = http_request(base_url, "GET", f"/api/orders/{order_id}", token=staff2_token)
        if s_idor == 403:
            print(f"[PASS] CHECK 3 - IDOR Tertutup: qa_staff2 ditolak membaca Order #{order_id} milik qa_staff (HTTP 403)")
        else:
            failures.append("CHECK 3 (IDOR / BOLA)")
            print(f"[FAIL] CHECK 3 - CELAH IDOR TERBUKTI! qa_staff2 berhasil membaca Order #{order_id} milik qa_staff!")
            print(f"       HTTP {s_idor} | Data bocor: {r_idor}")

        # 4. RBAC Bypass / Broken Function Level Authorization (OWASP A01)
        s_rbac, _, r_rbac = http_request(
            base_url, "POST", f"/api/orders/{order_id}/approve", token=staff1_token
        )
        if s_rbac == 403:
            print(f"[PASS] CHECK 4 - RBAC Terjaga: qa_staff ditolak menyetujui Order #{order_id} (HTTP 403)")
        else:
            failures.append("CHECK 4 (RBAC Bypass / BFLA)")
            print(f"[FAIL] CHECK 4 - CELAH RBAC TERBUKTI! qa_staff (bukan manager) berhasil self-approve Order #{order_id}!")
            print(f"       HTTP {s_rbac} | Respons server: {r_rbac}")

        # 5. Verifikasi Positive Path: Manager tetap boleh baca & approve
        s_mgr_read, _, _ = http_request(base_url, "GET", f"/api/orders/{order_id}", token=manager_token)
        s_mgr_app, _, r_mgr_app = http_request(
            base_url, "POST", f"/api/orders/{order_id}/approve", token=manager_token
        )
        if s_mgr_read == 200 and s_mgr_app == 200 and json.loads(r_mgr_app).get("status") == "APPROVED":
            print(f"[PASS] CHECK 5 - Positive Path: qa_manager tetap bisa membaca & menyetujui Order #{order_id} (HTTP 200)")
        else:
            failures.append("CHECK 5 (Manager Positive Path)")
            print(f"[FAIL] CHECK 5 - Manager gagal membaca/menyetujui Order #{order_id} (read={s_mgr_read}, approve={s_mgr_app})")

        print("\n=== RINGKASAN AUDIT ===")
        if failures:
            print(f"STATUS: GAGAL ({len(failures)} celah terdeteksi): {', '.join(failures)}")
            return 1
        print("STATUS: LULUS 100% (0 celah runtime tersisa)")
        return 0
    finally:
        httpd.shutdown()
        httpd.server_close()
        tmp_dir.cleanup()


if __name__ == "__main__":
    raise SystemExit(main())
