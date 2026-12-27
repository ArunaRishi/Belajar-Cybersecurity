"""Inventra Lab - Local 3-Stage CI/CD Quality Gate Orchestrator (Modul 7).

Menjalankan seluruh gerbang mutu dari Modul 2 sampai Modul 6 secara berurutan (Fail-Fast),
persis seperti alur GitHub Actions di .github/workflows/qa-security.yml.

Contoh penggunaan:
  python qa/run_full_pipeline.py                 # Jalankan semua 3 tahap (Stage 1 -> 2 -> 3)
  python qa/run_full_pipeline.py --stage static  # Hanya Stage 1 (Semgrep + Trivy)
  python qa/run_full_pipeline.py --stage functional  # Hanya Stage 2 (DAST + Newman + Playwright + Selenium)
  python qa/run_full_pipeline.py --stage perf    # Hanya Stage 3 (Grafana k6 Load Test)
"""

import argparse
import shutil
import subprocess
import sys
import time
from pathlib import Path

LAB_ROOT = Path(__file__).resolve().parent.parent


def resolve_pytest() -> str:
    venv_pytest = LAB_ROOT / ".venv" / "Scripts" / "pytest.exe"
    if venv_pytest.exists():
        return str(venv_pytest)
    return "pytest"


def resolve_npm() -> str:
    return shutil.which("npm.cmd") or shutil.which("npm") or "npm"


def build_stages() -> dict[str, list[tuple[str, list[str]]]]:
    npm_bin = resolve_npm()
    pytest_bin = resolve_pytest()
    return {
        "static": [
            (
                "Stage 1A - Semgrep Custom Rules Self-Test",
                [
                    "semgrep",
                    "--metrics=off",
                    "--test",
                    "--config",
                    "qa/security/custom-rules.yaml",
                    "qa/security/custom-rules.py",
                ],
            ),
            (
                "Stage 1B - Semgrep SAST Blocking Gate",
                [
                    "semgrep",
                    "scan",
                    "--metrics=off",
                    "--error",
                    "--config",
                    "qa/security/custom-rules.yaml",
                    "backend",
                    "frontend",
                ],
            ),
            (
                "Stage 1C - Trivy SCA & Secret Blocking Gate",
                [
                    "trivy",
                    "fs",
                    "--scanners",
                    "vuln,secret",
                    "--severity",
                    "HIGH,CRITICAL",
                    "--skip-dirs",
                    "qa/api/node_modules",
                    "--skip-dirs",
                    "qa/playwright/node_modules",
                    "--skip-dirs",
                    ".venv",
                    "--skip-dirs",
                    ".tools",
                    "--skip-dirs",
                    "reports",
                    "--exit-code",
                    "1",
                    ".",
                ],
            ),
            (
                "Stage 1D - Trivy Dockerfile Config Gate",
                [
                    "trivy",
                    "config",
                    "--skip-dirs",
                    "qa/api/node_modules",
                    "--skip-dirs",
                    "qa/playwright/node_modules",
                    "--skip-dirs",
                    ".venv",
                    "--skip-dirs",
                    ".tools",
                    "--skip-dirs",
                    "reports",
                    "--exit-code",
                    "1",
                    ".",
                ],
            ),
        ],
        "functional": [
            (
                "Stage 2A - DAST & Runtime Access Control Audit",
                [sys.executable, "qa/security/dast_runtime_audit.py"],
            ),
            (
                "Stage 2B - Newman API Functional & Security Regression",
                ["node", "qa/api/run-newman.mjs"],
            ),
            (
                "Stage 2C - Playwright Modern E2E (storageState + Mocking)",
                [npm_bin, "--prefix", "qa/playwright", "test"],
            ),
            (
                "Stage 2D - Selenium CSV Data-Driven Suite",
                [
                    pytest_bin,
                    "qa/selenium/tests/test_item_form_ddt.py",
                    "-v",
                    "--html=reports/selenium-report.html",
                    "--self-contained-html",
                ],
            ),
        ],
        "perf": [
            (
                "Stage 3A - Grafana k6 Load Test (p95<500ms, err<1%)",
                ["node", "qa/perf/run-k6.mjs"],
            ),
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Inventra Lab Quality Gate Runner")
    parser.add_argument(
        "--stage",
        choices=["all", "static", "functional", "perf"],
        default="all",
        help="Pilih tahap CI yang ingin dijalankan",
    )
    args = parser.parse_args()

    stages_map = build_stages()
    selected = ["static", "functional", "perf"] if args.stage == "all" else [args.stage]
    results = []

    print(f"=== INVENTRA LAB CI/CD QUALITY GATE RUNNER (stage={args.stage}) ===\n")
    pipeline_start = time.perf_counter()

    for stage_key in selected:
        for label, cmd in stages_map[stage_key]:
            print(f"[RUN ] {label}")
            t0 = time.perf_counter()
            proc = subprocess.run(cmd, cwd=str(LAB_ROOT))
            elapsed = time.perf_counter() - t0
            passed = proc.returncode == 0
            results.append((label, proc.returncode, elapsed))
            status = "PASS" if passed else "FAIL"
            print(f"[{status}] {label} (exit={proc.returncode}, {elapsed:.1f}s)\n")
            if not passed:
                print(f"!!! FAIL-FAST: Pipeline dihentikan karena '{label}' gagal !!!\n")
                break
        else:
            continue
        break

    total_time = time.perf_counter() - pipeline_start
    print("=== QUALITY GATE SCORECARD ===")
    for label, code, elapsed in results:
        icon = "PASS" if code == 0 else "FAIL"
        print(f"  [{icon}] {label:<56} | exit={code} | {elapsed:>5.1f}s")
    print(f"\nTotal durasi: {total_time:.1f}s")

    failed = [r for r in results if r[1] != 0]
    if failed:
        print(f"VERDICT: BLOCKED ({len(failed)} gate gagal)")
        return 1
    print("VERDICT: GO-LIVE READY (Seluruh Quality Gate LULUS 100%)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
