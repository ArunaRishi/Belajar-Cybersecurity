"""Inventra Lab - Web UI & REST API Server (Pure Python Stdlib).

Jalankan dengan: python backend/server.py
Akses di: http://127.0.0.1:8000

CATATAN LAB:
- Sengaja BELUM menambahkan Security Headers (CSP, X-Frame-Options, nosniff) -> bahan Modul 4 (DAST).
- Sengaja BELUM memeriksa role=='manager' di POST /api/orders/{id}/approve -> bahan Modul 4 & 6 (RBAC).
- Sengaja BELUM memeriksa kepemilikan order di GET /api/orders/{id} -> bahan Modul 4 (IDOR).
"""

import base64
import hashlib
import hmac
import html
import json
import os
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

import repository as repo

TOKEN_SECRET = os.getenv("LAB_TOKEN_SECRET", "inventra-local-lab-dev-key").encode()
ENABLE_SECURITY_HEADERS = os.getenv("ENABLE_SECURITY_HEADERS", "true").lower() == "true"


def sign_token(username: str, role: str) -> str:
    payload = base64.urlsafe_b64encode(
        json.dumps({"username": username, "role": role}).encode()
    ).decode()
    sig = hmac.new(TOKEN_SECRET, payload.encode(), hashlib.sha256).hexdigest()
    return f"{payload}.{sig}"


def verify_token(token: str):
    if not token or "." not in token:
        return None
    payload, sig = token.split(".", 1)
    expected = hmac.new(TOKEN_SECRET, payload.encode(), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(sig, expected):
        return None
    try:
        return json.loads(base64.urlsafe_b64decode(payload.encode()).decode())
    except Exception:
        return None


FRONTEND_HTML = """<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Inventra Lab - QA Automation &amp; Security</title>
  <style>
    body { font-family: 'Segoe UI', Arial, sans-serif; margin: 0; background: #f8fafc; color: #0f172a; }
    header { background: #0f2b46; color: #fff; padding: 14px 24px; display: flex; justify-content: space-between; align-items: center; }
    header a { color: #67e8f9; margin-left: 16px; text-decoration: none; font-weight: 600; }
    main { max-width: 760px; margin: 28px auto; background: #fff; padding: 24px; border-radius: 8px; border: 1px solid #cbd5e1; }
    h1, h2 { color: #0f2b46; margin-top: 0; }
    label { display: block; font-weight: 600; margin: 12px 0 4px; }
    input, select { width: 100%; padding: 10px; border: 1px solid #94a3b8; border-radius: 5px; box-sizing: border-box; font-size: 14px; }
    button { margin-top: 16px; background: #0e7490; color: #fff; border: none; padding: 10px 18px; border-radius: 5px; cursor: pointer; font-weight: 600; min-height: 44px; }
    button:hover { background: #0f2b46; }
    .alert { margin-top: 14px; padding: 12px; border-radius: 5px; display: none; font-weight: 600; }
    .alert.ok { display: block; background: #dcfce7; color: #166534; border: 1px solid #86efac; }
    .alert.err { display: block; background: #fee2e2; color: #991b1b; border: 1px solid #fca5a5; }
    table { width: 100%; border-collapse: collapse; margin-top: 14px; }
    th, td { border: 1px solid #cbd5e1; padding: 8px 10px; text-align: left; }
    th { background: #0f2b46; color: #fff; }
    .badge { display: inline-block; padding: 3px 8px; border-radius: 4px; font-weight: 700; font-size: 12px; background: #e0f2fe; color: #0f2b46; }
  </style>
</head>
<body>
  <header>
    <strong>Inventra Lab</strong>
    <nav>
      <a href="/dashboard">Dashboard</a>
      <a href="/items/new">Tambah Item</a>
      <a href="/orders/new">Buat Order</a>
      <a href="/login">Login</a>
    </nav>
  </header>
  <main id="app"></main>
  <script src="/static/app.js"></script>
</body>
</html>
"""

FRONTEND_JS = r"""// Inventra Lab Frontend Script
// CATATAN LAB (Modul 2 - Semgrep): Fungsi renderSearchResult sengaja memakai innerHTML!

function getToken() { return localStorage.getItem('inventra_token') || ''; }
function getRole() { return localStorage.getItem('inventra_role') || ''; }

async function apiFetch(url, options = {}) {
  const headers = Object.assign({ 'Content-Type': 'application/json' }, options.headers || {});
  if (getToken()) headers['Authorization'] = 'Bearer ' + getToken();
  const res = await fetch(url, Object.assign({}, options, { headers }));
  const data = await res.json().catch(() => ({}));
  return { status: res.status, data };
}

function showAlert(msg, isError = false) {
  const el = document.querySelector('[data-testid="alert"]');
  if (!el) return;
  el.textContent = msg;
  el.className = 'alert ' + (isError ? 'err' : 'ok');
}

function renderSearchPreview(keyword) {
  const box = document.getElementById('search-preview');
  if (box) {
    // [FIXED - MODUL 2/4] Gunakan textContent agar aman dari DOM XSS
    box.textContent = 'Hasil pencarian untuk: ' + keyword;
  }
}

async function mount() {
  const path = window.location.pathname;
  const app = document.getElementById('app');

  if (path === '/' || path === '/login') {
    app.innerHTML = `
      <h1>Masuk ke Inventra Lab</h1>
      <p>Akun uji: <code>qa_staff / StaffLab123!</code> atau <code>qa_manager / ManagerLab123!</code></p>
      <form id="login-form">
        <label for="username">Username</label>
        <input id="username" data-testid="input-username" autocomplete="username" />
        <label for="password">Password</label>
        <input id="password" type="password" data-testid="input-password" autocomplete="current-password" />
        <button type="submit" data-testid="btn-login">Masuk</button>
      </form>
      <div role="alert" data-testid="alert" class="alert"></div>
    `;
    document.getElementById('login-form').addEventListener('submit', async (e) => {
      e.preventDefault();
      const username = document.querySelector('[data-testid="input-username"]').value.trim();
      const password = document.querySelector('[data-testid="input-password"]').value;
      const { status, data } = await apiFetch('/api/auth/login', {
        method: 'POST',
        body: JSON.stringify({ username, password }),
      });
      if (status === 200) {
        localStorage.setItem('inventra_token', data.access_token);
        localStorage.setItem('inventra_role', data.user.role);
        window.location.href = '/dashboard';
      } else {
        showAlert(data.error || 'Login gagal', true);
      }
    });
    return;
  }

  if (path === '/dashboard') {
    const { data } = await apiFetch('/api/items');
    const rows = (data.items || []).map(
      (it) => `<tr><td>${it.sku}</td><td>${it.name}</td><td>${it.stock}</td></tr>`
    ).join('');
    app.innerHTML = `
      <h1 data-testid="dashboard-title">Dashboard</h1>
      <p>Peran aktif: <span class="badge" data-testid="active-role">${getRole() || 'tamu'}</span></p>
      <div id="search-preview"></div>
      <table>
        <thead><tr><th>SKU</th><th>Nama Item</th><th>Stok</th></tr></thead>
        <tbody>${rows}</tbody>
      </table>
    `;
    return;
  }

  if (path === '/items/new') {
    app.innerHTML = `
      <h1>Tambah Item Inventaris</h1>
      <form id="item-form">
        <label for="nama">Nama Item</label>
        <input id="nama" data-testid="input-nama" />
        <label for="sku">Kode SKU</label>
        <input id="sku" data-testid="input-sku" />
        <label for="stok">Stok Awal</label>
        <input id="stok" data-testid="input-stok" type="number" />
        <button type="submit" data-testid="btn-simpan">Simpan</button>
      </form>
      <div role="alert" data-testid="alert" class="alert"></div>
    `;
    document.getElementById('item-form').addEventListener('submit', async (e) => {
      e.preventDefault();
      const name = document.querySelector('[data-testid="input-nama"]').value;
      const sku = document.querySelector('[data-testid="input-sku"]').value;
      const stock = document.querySelector('[data-testid="input-stok"]').value;
      const { status, data } = await apiFetch('/api/items', {
        method: 'POST',
        body: JSON.stringify({ name, sku, stock: Number(stock) }),
      });
      if (status === 201) {
        showAlert('Data item berhasil disimpan', false);
      } else {
        showAlert(data.error || 'Terjadi gangguan server, coba lagi', true);
      }
    });
    return;
  }

  if (path === '/orders/new') {
    const { data } = await apiFetch('/api/items');
    const opts = (data.items || []).map(
      (it) => `<option value="${it.sku}">${it.sku} - ${it.name} (Stok: ${it.stock})</option>`
    ).join('');
    app.innerHTML = `
      <h1>Ajukan Order Pengadaan</h1>
      <form id="order-form">
        <label for="sku">Pilih Item</label>
        <select id="sku" data-testid="select-sku">${opts}</select>
        <label for="qty">Kuantitas</label>
        <input id="qty" data-testid="input-qty" type="number" value="1" />
        <label for="note">Catatan</label>
        <input id="note" data-testid="input-note" />
        <button type="submit">Ajukan Order</button>
      </form>
      <div role="alert" data-testid="alert" class="alert"></div>
      <p>ID Order Baru: <strong data-testid="created-order-id"></strong></p>
    `;
    document.getElementById('order-form').addEventListener('submit', async (e) => {
      e.preventDefault();
      const sku = document.querySelector('[data-testid="select-sku"]').value;
      const qty = Number(document.querySelector('[data-testid="input-qty"]').value);
      const note = document.querySelector('[data-testid="input-note"]').value;
      const { status, data: resData } = await apiFetch('/api/orders', {
        method: 'POST',
        body: JSON.stringify({ sku, qty, note }),
      });
      if (status === 201) {
        showAlert('Order berhasil diajukan', false);
        document.querySelector('[data-testid="created-order-id"]').textContent = String(resData.id);
      } else {
        showAlert(resData.error || 'Gagal mengajukan order', true);
      }
    });
    return;
  }

  const orderMatch = path.match(/^\/orders\/(\d+)$/);
  if (orderMatch) {
    const orderId = orderMatch[1];
    const { status, data } = await apiFetch('/api/orders/' + orderId);
    if (status !== 200) {
      app.innerHTML = `<h1>Order #${orderId}</h1><p>${data.error || 'Tidak ditemukan'}</p>`;
      return;
    }
    const approveBtn = getRole() === 'manager'
      ? `<button id="btn-approve">Setujui Order</button>`
      : '';
    app.innerHTML = `
      <h1>Detail Order #${data.id}</h1>
      <p>SKU: <strong>${data.sku}</strong> | Qty: <strong>${data.qty}</strong></p>
      <p>Status: <span class="badge" data-testid="order-status-badge">${data.status}</span></p>
      ${approveBtn}
      <div role="alert" data-testid="alert" class="alert"></div>
    `;
    const btn = document.getElementById('btn-approve');
    if (btn) {
      btn.addEventListener('click', async () => {
        const res = await apiFetch('/api/orders/' + orderId + '/approve', { method: 'POST' });
        if (res.status === 200) {
          document.querySelector('[data-testid="order-status-badge"]').textContent = res.data.status;
          showAlert('Order berhasil disetujui', false);
        } else {
          showAlert(res.data.error || 'Gagal menyetujui order', true);
        }
      });
    }
  }
}

mount();
"""


class InventraHandler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        return  # Keep test output clean

    def _add_common_headers(self):
        if ENABLE_SECURITY_HEADERS:
            self.send_header("X-Frame-Options", "DENY")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Referrer-Policy", "strict-origin-when-cross-origin")
            self.send_header(
                "Content-Security-Policy",
                "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; object-src 'none'; frame-ancestors 'none';",
            )

    def _send_json(self, status: int, body: dict):
        raw = json.dumps(body).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self._add_common_headers()
        self.end_headers()
        self.wfile.write(raw)

    def _send_text(self, status: int, content_type: str, body: str):
        raw = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(raw)))
        self._add_common_headers()
        self.end_headers()
        self.wfile.write(raw)

    def _read_json(self):
        length = int(self.headers.get("Content-Length", "0"))
        if length == 0:
            return {}
        try:
            return json.loads(self.rfile.read(length).decode("utf-8"))
        except Exception:
            return None

    def _current_user(self):
        auth = self.headers.get("Authorization", "")
        if not auth.startswith("Bearer "):
            return None
        return verify_token(auth[7:].strip())

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path

        if path == "/api/health":
            return self._send_json(200, {"status": "ok", "service": "inventra-lab"})

        if path == "/api/items":
            return self._send_json(200, {"items": repo.list_items()})

        if path == "/api/items/search":
            q = parse_qs(parsed.query).get("q", [""])[0]
            return self._send_json(200, {"items": repo.search_items(q)})

        order_match = re.match(r"^/api/orders/(\d+)$", path)
        if order_match:
            user = self._current_user()
            if not user:
                return self._send_json(401, {"error": "unauthorized"})
            order = repo.get_order(int(order_match.group(1)))
            if not order:
                return self._send_json(404, {"error": "order tidak ditemukan"})
            # [FIXED - MODUL 4 IDOR] Hanya pemilik order atau manager yang boleh membaca
            if user["role"] != "manager" and order["created_by"] != user["username"]:
                return self._send_json(403, {"error": "forbidden: Anda tidak berhak mengakses order ini"})
            return self._send_json(200, order)

        if path == "/static/app.js":
            return self._send_text(200, "application/javascript; charset=utf-8", FRONTEND_JS)

        if path in ("/", "/login", "/dashboard", "/items/new", "/orders/new") or re.match(r"^/orders/\d+$", path):
            return self._send_text(200, "text/html; charset=utf-8", FRONTEND_HTML)

        return self._send_json(404, {"error": "endpoint tidak ditemukan"})

    def do_POST(self):
        parsed = urlparse(self.path)
        path = parsed.path
        body = self._read_json()
        if body is None:
            return self._send_json(400, {"error": "JSON tidak valid"})

        if path == "/api/auth/login":
            user = repo.find_user(body.get("username", ""), body.get("password", ""))
            if not user:
                return self._send_json(401, {"error": "Username atau password salah"})
            token = sign_token(user["username"], user["role"])
            return self._send_json(200, {"access_token": token, "user": user})

        if path == "/api/items":
            name = str(body.get("name", "")).strip()
            sku = str(body.get("sku", "")).strip()
            try:
                stock = int(body.get("stock", 0))
            except Exception:
                return self._send_json(422, {"error": "Stok harus berupa angka"})

            if not name:
                return self._send_json(422, {"error": "Nama item wajib diisi"})
            if len(name) < 3:
                return self._send_json(422, {"error": "Nama item minimal 3 karakter"})
            if len(name) > 80:
                return self._send_json(422, {"error": "Maksimal 80 karakter"})
            if "<script" in name.lower() or "onerror=" in name.lower():
                return self._send_json(422, {"error": "Karakter tidak diizinkan atau tersanitasi"})
            if stock < 0:
                return self._send_json(422, {"error": "Stok tidak boleh bernilai negatif"})
            if not sku:
                return self._send_json(422, {"error": "SKU wajib diisi"})

            try:
                item = repo.create_item(sku, html.escape(name), stock)
                return self._send_json(201, item)
            except Exception:
                return self._send_json(409, {"error": "SKU sudah terdaftar"})

        if path == "/api/orders":
            user = self._current_user()
            if not user:
                return self._send_json(401, {"error": "unauthorized"})
            sku = str(body.get("sku", "")).strip()
            if not sku:
                return self._send_json(422, {"error": "SKU wajib diisi"})
            try:
                qty = int(body.get("qty", 0))
            except Exception:
                return self._send_json(422, {"error": "Kuantitas tidak valid"})
            if qty < 1:
                return self._send_json(422, {"error": "Kuantitas minimal 1"})

            note = html.escape(str(body.get("note", "")))
            order, err = repo.create_order(sku, qty, note, user["username"])
            if err:
                return self._send_json(422, {"error": err})
            return self._send_json(201, order)

        approve_match = re.match(r"^/api/orders/(\d+)/approve$", path)
        if approve_match:
            user = self._current_user()
            if not user:
                return self._send_json(401, {"error": "unauthorized"})
            # [FIXED - MODUL 4 RBAC] Otorisasi peran wajib ditegakkan di backend
            if user["role"] != "manager":
                return self._send_json(403, {"error": "forbidden: hanya manager yang dapat menyetujui order"})
            order = repo.approve_order(int(approve_match.group(1)))
            if not order:
                return self._send_json(404, {"error": "order tidak ditemukan"})
            return self._send_json(200, order)

        return self._send_json(404, {"error": "endpoint tidak ditemukan"})


class HighConcurrencyHTTPServer(ThreadingHTTPServer):
    request_queue_size = 128
    daemon_threads = True


def run_server(port: int = 8000):
    repo.init_db()
    server = HighConcurrencyHTTPServer(("127.0.0.1", port), InventraHandler)
    print(f"Inventra Lab aktif di http://127.0.0.1:{port}")
    server.serve_forever()


if __name__ == "__main__":
    run_server(int(os.getenv("PORT", "8000")))
