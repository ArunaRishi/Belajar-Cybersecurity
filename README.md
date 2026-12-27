# Belajar Cybersecurity: QA Automation & DevSecOps Lab

[![QA Automation & DevSecOps Pipeline](https://github.com/ArunaRishi/Belajar-Cybersecurity/actions/workflows/qa-security.yml/badge.svg)](https://github.com/ArunaRishi/Belajar-Cybersecurity/actions/workflows/qa-security.yml)

Portofolio praktik langsung **QA Automation & Application Security (DevSecOps)** dari nol hingga CI/CD GitHub Actions terotomatisasi — mencakup **SAST (Semgrep + SARIF)**, **SCA/Secret/Docker IaC & SBOM (Trivy + SARIF)**, **DAST (OWASP ZAP Baseline + Audit OWASP A01 IDOR/RBAC)**, **UI Automation (Selenium POM+CSV & Playwright)**, **API Regression (Postman/Newman)**, serta **Load Testing & Tuning Performa (Grafana k6 + SQLite WAL)**.

---

## Arsitektur CI/CD 3-Tahap (*Fail-Fast* & Paralel)

```mermaid
flowchart LR
  S1["Stage 1: SAST Semgrep + Trivy SCA/Docker + SARIF + SBOM"]
  S2A["Stage 2A: DAST Audit + OWASP ZAP + Newman API"]
  S2B["Stage 2B: Playwright Modern E2E"]
  S2C["Stage 2C: Selenium CSV Data-Driven"]
  S3["Stage 3: Grafana k6 Load SLA"]

  S1 --> S2A
  S1 --> S2B
  S1 --> S2C
  S2A --> S3
  S2B --> S3
  S2C --> S3
```

![Bukti Pipeline GitHub Actions Hijau](docs/github-actions-pipeline.png)

---

## Hasil Eksperimen Optimasi Performa (Grafana k6 — 20 Virtual Users)

Saat uji beban 20 Virtual Users serentak (`GET /api/items`, `GET /api/items/search`, `POST /api/orders`), k6 mendeteksi antrean *write lock* SQLite (`max = 2.12s`) dan koneksi tertolak (`0.16%`) akibat default TCP backlog Python (`request_queue_size = 5`). Setelah mengaktifkan **SQLite WAL Mode** (`PRAGMA journal_mode = WAL`, `busy_timeout = 10000`) di `backend/repository.py` dan menaikkan TCP backlog ke `128` di `backend/server.py`:

| Metrik Grafana k6 (20 VU, 20 detik) | Sebelum Optimasi | Sesudah SQLite WAL + Backlog 128 | Peningkatan |
| :--- | :---: | :---: | :--- |
| **Latency Maksimum (`max`)** | `2.12 detik` | **`478.28 ms`** | **4.4x lebih cepat** (`< 500ms` SLA!) |
| **Error Rate (`http_req_failed`)** | `0.16%` (4 gagal) | **`0.00%` (0 gagal)** | **Nol koneksi gagal** |
| **Functional Checks (`checks`)** | `99.83%` | **`100.00%` (1.924/1.924)** | **Lulus sempurna** |
| **Persentil 95 (`p(95)`)** | `68.48 ms` | **`115.37 ms`** | Tetap jauh di bawah batas `< 500ms` |

---

## Struktur Proyek

```text
belajar-cybersecurity/
├── .github/workflows/
│   └── qa-security.yml         # Pipeline CI/CD 3-Tahap: SARIF + Paralel Stage 2 + OWASP ZAP + k6
├── docs/
│   └── github-actions-pipeline.png
├── latihan-saya/               # Praktik hands-on mandiri (Bab 1-10)
│   ├── app/                    # Kode Python & perbaikan SQL Injection
│   ├── rules/                  # Custom Rule Semgrep + Unit Test (--test)
│   ├── dast_lab/               # Server mini DAST: Security Headers, IDOR & RBAC
│   ├── selenium_pom/           # Selenium + Pytest (POM, CSV Data-Driven, Auto-Screenshot)
│   ├── playwright_saya/        # Playwright Modern E2E (storageState + API 500 Mocking)
│   ├── api_saya/               # Postman Collection & Environment (Newman CLI)
│   ├── k6_saya/                # Skrip Load Testing Grafana k6 (20 VU + SLA Thresholds)
│   ├── Dockerfile              # Hardened Dockerfile (non-root user + HEALTHCHECK)
│   ├── requirements.txt        # Dependensi aman bebas CVE HIGH/CRITICAL
│   └── pipeline_saya.py        # Orchestrator 3-Tahap CI/CD Fail-Fast lokal
└── qa-lab-inventra/            # Aplikasi target mini Inventra Lab & full QA suite
    ├── backend/                # Web UI & REST API Python stdlib + SQLite WAL
    ├── frontend/               # Widget pencarian frontend (XSS safe)
    ├── qa/                     # Suite lengkap SAST, DAST/ZAP, Selenium, Playwright, Newman, k6
    └── docs/                   # Release Sign-Off & QA Governance Checklist
```

---

## Ringkasan Materi & Tool yang Dipraktikkan

| Modul | Fokus | Tool & Integrasi |
| :--- | :--- | :--- |
| **Bab 1-2** | Shift-Left, SAST, Custom Rule & Rule Unit Test | Semgrep + SARIF Code Scanning |
| **Bab 3** | SCA (CVE), Secret Scanning, Dockerfile IaC & SBOM | Trivy + SARIF + CycloneDX |
| **Bab 4** | DAST & Runtime Security (Headers, OWASP A01 IDOR & RBAC) | OWASP ZAP Baseline (Docker) + Python Audit |
| **Bab 5** | UI Automation (Page Object Model, Explicit Wait, CSV DDT) | Selenium + Pytest + HTML Report |
| **Bab 6** | Modern E2E (`storageState`, Auto-Wait, API 500 Mocking) | Playwright + TypeScript |
| **Bab 7** | API Functional & Security Regression (*Request Chaining*) | Postman / Newman + `htmlextra` |
| **Bab 8** | Performance & Load Testing (`stages`, `p(95)`, SQLite WAL) | Grafana k6 |
| **Bab 9-10** | CI/CD 3-Stage Paralel *Fail-Fast*, KPI & Release Sign-Off | GitHub Actions + Local Orchestrator |

---

## Cara Menjalankan Lokal

1. Jalankan server target `Inventra Lab`:
   ```powershell
   cd qa-lab-inventra
   python backend\server.py
   ```
2. Di terminal kedua, jalankan seluruh 3 tahap *Quality Gate* lokal:
   ```powershell
   cd latihan-saya
   python pipeline_saya.py
   ```
