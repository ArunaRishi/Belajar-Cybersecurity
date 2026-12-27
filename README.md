# Belajar Cybersecurity: QA Automation & DevSecOps Lab

[![QA Automation & DevSecOps Pipeline](https://github.com/ArunaRishi/Belajar-Cybersecurity/actions/workflows/qa-security.yml/badge.svg)](https://github.com/ArunaRishi/Belajar-Cybersecurity/actions/workflows/qa-security.yml)

Repositori latihan praktik langsung **QA Automation & Application Security (DevSecOps)** dari Bab 1 sampai Bab 10, mencakup SAST, SCA/IaC, DAST, UI Automation, API Automation, Load Testing, dan CI/CD Quality Gates.

## Struktur Proyek

```text
belajar-cybersecurity/
├── latihan-saya/               # Praktik hands-on mandiri (Bab 1-10)
│   ├── app/                    # Contoh kode Python & perbaikan SQL Injection
│   ├── rules/                  # Custom Rule Semgrep + Unit Test (--test)
│   ├── dast_lab/               # Server mini DAST: Security Headers, IDOR & RBAC
│   ├── selenium_pom/           # Selenium + Pytest (POM, CSV Data-Driven, Auto-Screenshot)
│   ├── playwright_saya/        # Playwright Modern E2E (storageState + API 500 Mocking)
│   ├── api_saya/               # Postman Collection & Environment (Newman CLI)
│   ├── k6_saya/                # Skrip Load Testing Grafana k6 (20 VU + SLA Thresholds)
│   ├── Dockerfile              # Hardened Dockerfile (non-root user + HEALTHCHECK)
│   ├── requirements.txt        # Dependensi aman bebas CVE HIGH/CRITICAL
│   └── pipeline_saya.py        # Orchestrator 3-Tahap CI/CD Fail-Fast lokal
└── qa-lab-inventra/            # Aplikasi target mini Inventra Lab + CI GitHub Actions
    ├── backend/                # Web UI & REST API Python stdlib + SQLite
    ├── frontend/               # Widget pencarian frontend (XSS safe)
    ├── qa/                     # Suite lengkap SAST, DAST, Selenium, Playwright, Newman, k6
    ├── docs/                   # Release Sign-Off & QA Governance Checklist
    └── .github/workflows/      # Template GitHub Actions 3-Stage Quality Gates
```

## Ringkasan Materi & Tool yang Dipraktikkan

| Modul | Fokus | Tool Utama |
| :--- | :--- | :--- |
| **Bab 1-2** | Shift-Left, SAST, Custom Rule & Rule Unit Test | Semgrep |
| **Bab 3** | SCA (CVE), Secret Scanning, Dockerfile IaC & CycloneDX SBOM | Trivy |
| **Bab 4** | DAST & Runtime Security (Security Headers, OWASP A01 IDOR & RBAC) | Python HTTP Audit / OWASP ZAP |
| **Bab 5** | UI Automation (Page Object Model, Explicit Wait, CSV Data-Driven) | Selenium + Pytest |
| **Bab 6** | Modern E2E (`storageState`, Auto-Wait, Network API Mocking) | Playwright |
| **Bab 7** | API Functional & Security Regression (*Request Chaining*) | Postman / Newman |
| **Bab 8** | Performance & Load Testing (`stages`, `p(95)`, SLA `thresholds`) | Grafana k6 |
| **Bab 9-10** | CI/CD 3-Stage *Fail-Fast*, Branch Protection, KPI & Release Sign-Off | GitHub Actions / Orchestrator |

## Cara Menjalankan Cepat (Lokal)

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
