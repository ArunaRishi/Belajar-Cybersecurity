import http from 'k6/http';
import { check, sleep } from 'k6';

export const options = {
  stages: [
    { duration: '5s', target: 10 },
    { duration: '5s', target: 20 },
    { duration: '5s', target: 0 },
  ],
  thresholds: {
    http_req_duration: ['p(95)<500'],
    http_req_failed: ['rate<0.01'],
    checks: ['rate>0.99'],
  },
};

const BASE_URL = 'http://127.0.0.1:8000';

export function setup() {
  const login = http.post(
    `${BASE_URL}/api/auth/login`,
    JSON.stringify({ username: 'qa_staff', password: 'StaffLab123!' }),
    { headers: { 'Content-Type': 'application/json' } }
  );
  check(login, { 'setup login 200': (r) => r.status === 200 });

  // Siapkan 1 item berstok besar (jika belum ada) agar stok tidak habis saat 20 VU order
  const existing = http.get(`${BASE_URL}/api/items`).json('items') || [];
  if (!existing.some((it) => it.sku === 'INV-K6-999')) {
    http.post(
      `${BASE_URL}/api/items`,
      JSON.stringify({ sku: 'INV-K6-999', name: 'Item Uji Beban K6', stock: 100000 }),
      { headers: { 'Content-Type': 'application/json' } }
    );
  }

  return { token: login.json('access_token') };
}

export default function (data) {
  const headers = {
    'Content-Type': 'application/json',
    Authorization: `Bearer ${data.token}`,
  };

  const r1 = http.get(`${BASE_URL}/api/items`);
  check(r1, { 'GET /api/items 200': (r) => r.status === 200 });

  const r2 = http.get(`${BASE_URL}/api/items/search?q=Laptop`);
  check(r2, { 'GET /api/items/search 200': (r) => r.status === 200 });

  const r3 = http.post(
    `${BASE_URL}/api/orders`,
    JSON.stringify({ sku: 'INV-K6-999', qty: 1, note: 'latihan k6' }),
    { headers }
  );
  check(r3, { 'POST /api/orders 201': (r) => r.status === 201 });

  sleep(0.2);
}
