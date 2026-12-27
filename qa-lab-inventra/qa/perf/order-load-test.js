import http from 'k6/http';
import { check, sleep } from 'k6';

// Modul 6 (Bab 8): Load Testing & SLA Quality Gate dengan Grafana k6
export const options = {
  stages: [
    { duration: '5s', target: 10 },  // Ramp-up: naik bertahap ke 10 Virtual Users
    { duration: '10s', target: 20 }, // Steady Load: tahan beban 20 Virtual Users serentak
    { duration: '5s', target: 0 },   // Ramp-down: turun perlahan ke 0
  ],
  thresholds: {
    http_req_duration: ['p(95)<500'], // SLA: 95% respons WAJIB di bawah 500ms
    http_req_failed: ['rate<0.01'],   // SLA: Error rate WAJIB di bawah 1%
    checks: ['rate>0.99'],            // SLA: >99% assertion fungsional lulus
  },
};

const BASE_URL = __ENV.BASE_URL || 'http://127.0.0.1:18087';

export function setup() {
  // 1. Login sekali sebagai staff untuk mendapatkan token
  const loginRes = http.post(
    `${BASE_URL}/api/auth/login`,
    JSON.stringify({ username: 'qa_staff', password: 'StaffLab123!' }),
    { headers: { 'Content-Type': 'application/json' } }
  );
  check(loginRes, { 'setup login 200': (r) => r.status === 200 });
  const token = loginRes.json('access_token');

  // 2. Siapkan 1 item khusus load test berstok besar agar tidak kehabisan stok saat 20 VU order
  http.post(
    `${BASE_URL}/api/items`,
    JSON.stringify({ sku: 'INV-LOAD-999', name: 'Item Uji Beban K6', stock: 100000 }),
    { headers: { 'Content-Type': 'application/json' } }
  );

  return { token };
}

export default function (data) {
  const authHeaders = {
    'Content-Type': 'application/json',
    Authorization: `Bearer ${data.token}`,
  };

  // Transaksi 1 (Read): Ambil daftar katalog item
  const resList = http.get(`${BASE_URL}/api/items`);
  check(resList, {
    'GET /api/items status 200': (r) => r.status === 200,
  });

  // Transaksi 2 (Read/Search): Cari item (menguji parameterized SQL di bawah beban)
  const resSearch = http.get(`${BASE_URL}/api/items/search?q=Laptop`);
  check(resSearch, {
    'GET /api/items/search status 200': (r) => r.status === 200,
  });

  // Transaksi 3 (Write): Buat order baru secara bersamaan
  const resOrder = http.post(
    `${BASE_URL}/api/orders`,
    JSON.stringify({ sku: 'INV-LOAD-999', qty: 1, note: 'k6 load test' }),
    { headers: authHeaders }
  );
  check(resOrder, {
    'POST /api/orders status 201': (r) => r.status === 201,
  });

  sleep(0.2); // Simulasi jeda baca manusia (think time)
}
