# Release Sign-Off & QA Governance Checklist — Inventra Lab v1.0.0

Dokumen ini menjadi bukti persetujuan rilis (*Go / No-Go Decision*) berdasarkan Bab 9 & Bab 10 Buku Panduan Lengkap QA Automation & Security.

---

## 1. Status Quality Gates (Wajib 100% Hijau Sebelum Merge / Release)

| Tahap | Gate / Tool | Kriteria Lulus (Exit Criteria) | Bukti Artefak | Status |
| :--- | :--- | :--- | :--- | :--- |
| **Stage 1A** | Semgrep Unit Test | 100% aturan custom (`ruleid`/`ok`) terverifikasi | `qa/security/custom-rules.yaml` | PASS |
| **Stage 1B** | Semgrep SAST (`--error`) | `0` temuan blocking (Raw SQL / DOM XSS) | CLI Exit Code `0` | PASS |
| **Stage 1C** | Trivy SCA & Secret (`--exit-code 1`) | `0` CVE `HIGH`/`CRITICAL` & `0` Secret Leak | `requirements.txt`, `.gitignore` | PASS |
| **Stage 1D** | Trivy IaC (`trivy config --exit-code 1`) | `0` misconfiguration (non-root `appuser`, `HEALTHCHECK`) | `Dockerfile` | PASS |
| **Stage 1E** | CycloneDX SBOM | Inventaris dependensi rilis tersimpan | `reports/sbom-inventra.cdx.json` | PASS |
| **Stage 2A** | DAST & Runtime Security Audit | 4 Security Headers aktif, IDOR `403`, RBAC `403` | `qa/security/dast_runtime_audit.py` | PASS |
| **Stage 2B** | Postman / Newman API Suite | `100%` assertion lulus (Contract, Chaining, Security) | `reports/newman-report.html` | PASS |
| **Stage 2C** | Playwright Modern E2E | `storageState` + E2E Approve + API 500 Mocking lulus | `reports/playwright-html/index.html` | PASS |
| **Stage 2D** | Selenium CSV Data-Driven | `6/6` kasus (Positive, Negative, Boundary, XSS) lulus | `reports/selenium-report.html` | PASS |
| **Stage 3A** | Grafana k6 Load Test (20 VU) | `p(95) < 500ms`, `http_req_failed < 1%`, `checks > 99%` | `reports/k6-summary.json` | PASS |

---

## 2. Aturan Branch Protection yang Wajib Diaktifkan di GitHub (`main`)

1. **Require a pull request before merging** (minimal 1 reviewer).
2. **Require status checks to pass before merging:** wajib centang `Stage 1: SAST (Semgrep) & SCA/Docker (Trivy)` dan `Stage 2: DAST, Newman API, Playwright & Selenium`.
3. **Do not allow bypassing the above settings** (termasuk administrator, kecuali prosedur *hotfix* darurat terdokumentasi).
4. **Secret Scanning & Push Protection** aktif di level repository.

---

## 3. Lima KPI Utama QA & DevSecOps (Evaluasi Bulanan)

| KPI | Formula Singkat | Target Sehat |
| :--- | :--- | :--- |
| **Defect Leakage Rate** | `(Bug lolos ke Produksi / Total Bug) x 100%` | `< 5%` |
| **Flaky Test Rate** | `(Tes gagal palsu tanpa perubahan kode / Total Run) x 100%` | `< 2%` |
| **MTTR Security (HIGH/CRITICAL)** | Rata-rata waktu dari CVE/SAST terdeteksi hingga ditambal | `< 72 jam` (Critical: `< 24 jam`) |
| **PR Pipeline Lead Time** | Durasi tunggu developer dari buka PR sampai Stage 1+2 selesai | `< 10 menit` |
| **Critical Flow Automation Coverage** | `%` alur bisnis utama yang terlindungi tes otomatis (API + E2E) | `>= 85%` |

---

## 4. Persetujuan Akhir (Release Sign-Off)

- **Versi Rilis:** `inventra-lab v1.0.0`
- **Risiko Tersisa (*Known Caveat*):** Pada beban 20 VU serentak di k6, `p(95)` aman di `116.79ms` (`< 500ms`), namun lonjakan tunggal `max` mencapai `3.31s` akibat *write lock* SQLite. **Tindak lanjut produksi:** aktifkan `SQLite WAL mode` atau migrasikan penyimpanan transaksi ke PostgreSQL sebelum trafik melampaui 50 VU serentak.
- **Keputusan Rilis:** **GO (Disetujui untuk Staging / Lab Release)**
- **QA Lead:** `[Tanda Tangan / Nama]` | **Security Champion:** `[Tanda Tangan / Nama]` | **Engineering Manager:** `[Tanda Tangan / Nama]`
