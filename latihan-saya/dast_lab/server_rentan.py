import json
from http.server import BaseHTTPRequestHandler, HTTPServer

ORDERS = {
    "1": {
        "id": 1,
        "pemilik": "andi",
        "barang": "Laptop Direksi",
        "catatan": "RAHASIA: Anggaran Q1 Rp 45 Juta",
        "status": "PENDING",
    }
}

class LabDASTHandler(BaseHTTPRequestHandler):
    def _kirim_json(self, kode, data):
        raw = json.dumps(data).encode("utf-8")
        self.send_response(kode)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        # [FIXED 1] Pasang 4 HTTP Security Headers
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "strict-origin-when-cross-origin")
        self.send_header("Content-Security-Policy", "default-src 'self'; frame-ancestors 'none'")
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        if self.path == "/health":
            return self._kirim_json(200, {"status": "ok"})

        if self.path.startswith("/orders/"):
            user = self.headers.get("X-User")
            role = self.headers.get("X-Role", "")
            if not user:
                return self._kirim_json(401, {"error": "Harus login dulu"})
            oid = self.path.split("/")[-1]
            order = ORDERS.get(oid)
            if not order:
                return self._kirim_json(404, {"error": "Order tidak ditemukan"})
            # [FIXED 2 - IDOR] Hanya pemilik order atau manager yang boleh baca
            if role != "manager" and user != order["pemilik"]:
                return self._kirim_json(403, {"error": "Forbidden: bukan order milik Anda"})
            return self._kirim_json(200, order)

        return self._kirim_json(404, {"error": "Not found"})

    def do_POST(self):
        if self.path.startswith("/orders/") and self.path.endswith("/approve"):
            user = self.headers.get("X-User")
            role = self.headers.get("X-Role", "")
            if not user:
                return self._kirim_json(401, {"error": "Harus login dulu"})
            oid = self.path.split("/")[2]
            order = ORDERS.get(oid)
            if not order:
                return self._kirim_json(404, {"error": "Order tidak ditemukan"})
            # [FIXED 3 - RBAC] Hanya manager yang boleh menyetujui order
            if role != "manager":
                return self._kirim_json(403, {"error": "Forbidden: hanya manager yang boleh approve"})
            order["status"] = "APPROVED"
            return self._kirim_json(200, order)

        return self._kirim_json(404, {"error": "Not found"})

print("Server Latihan DAST (AMAN) aktif di http://127.0.0.1:8001")
HTTPServer(("127.0.0.1", 8001), LabDASTHandler).serve_forever()
