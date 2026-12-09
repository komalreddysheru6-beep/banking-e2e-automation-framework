import argparse
import os
import shutil
import socket
import sqlite3
import subprocess
import sys
import tempfile
import time
from datetime import datetime
from pathlib import Path

import requests


ROOT = Path(__file__).resolve().parent
RUNTIME = ROOT / ".test_runtime"
REPORTS = ROOT / "reports"


def find_available_port():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def wait_for_server(process, base_url, timeout=30):
    deadline = time.monotonic() + timeout

    while time.monotonic() < deadline:
        if process.poll() is not None:
            raise RuntimeError("Application server exited unexpectedly")

        try:
            response = requests.get(
                f"{base_url}/health",
                timeout=2
            )

            if (
                response.status_code == 200
                and response.json().get("status") == "healthy"
            ):
                return

        except (requests.RequestException, ValueError):
            pass

        time.sleep(0.5)

    raise RuntimeError("Application health check timed out")


def verify_database(db_path):
    if not db_path.is_file():
        raise RuntimeError("Isolated database was not created")

    connection = sqlite3.connect(
        db_path.as_uri() + "?mode=ro",
        uri=True
    )

    try:
        result = connection.execute(
            "PRAGMA integrity_check"
        ).fetchone()[0]

        if result != "ok":
            raise RuntimeError(f"Database integrity: {result}")

        violations = connection.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()

        if violations:
            raise RuntimeError("Foreign key violations detected")

    finally:
        connection.close()


def stop_process(process):
    if process is None or process.poll() is not None:
        return

    process.terminate()

    try:
        process.wait(timeout=10)
    except subprocess.TimeoutExpired:
        process.kill()
        process.wait()


def main():
    parser = argparse.ArgumentParser(
        description="RDR2 Bank Automation Execution Engine"
    )

    parser.add_argument(
        "--mode",
        choices=["sequential", "parallel", "cross-browser"],
        default="parallel"
    )

    parser.add_argument(
        "--workers",
        type=int,
        default=2
    )

    parser.add_argument(
        "--keep-db",
        action="store_true"
    )

    parser.add_argument(
        "--open-report",
        action="store_true"
    )

    args = parser.parse_args()

    if args.workers < 1:
        parser.error("--workers must be at least 1")

    RUNTIME.mkdir(exist_ok=True)
    REPORTS.mkdir(exist_ok=True)

    run_id = datetime.now().strftime("%Y%m%d_%H%M%S_%f")

    report_dir = REPORTS / run_id
    report_dir.mkdir()

    runtime_dir = Path(
        tempfile.mkdtemp(
            prefix="automation_",
            dir=RUNTIME
        )
    )

    db_path = runtime_dir / "automation.db"
    port = find_available_port()
    base_url = f"http://127.0.0.1:{port}"

    env = os.environ.copy()

    env.update({
        "DATABASE_URL": f"sqlite:///{db_path}",
        "BANK_TEST_DB": str(db_path),
        "BANK_BASE_URL": base_url,
    })

    process = None
    status = 1
    started = time.monotonic()

    print("\n========== RDR2 BANK AUTOMATION ENGINE ==========")
    print("Run ID:", run_id)
    print("Execution mode:", args.mode)
    print("Application URL:", base_url)
    print("Isolated database:", db_path)
    print("Report directory:", report_dir)

    try:
        with (report_dir / "server.log").open("w") as server_log:

            process = subprocess.Popen(
                [
                    sys.executable,
                    "-m",
                    "uvicorn",
                    "app.main:app",
                    "--host",
                    "127.0.0.1",
                    "--port",
                    str(port)
                ],
                cwd=ROOT,
                env=env,
                stdout=server_log,
                stderr=subprocess.STDOUT
            )

            print("\nStarting isolated application server...")

            wait_for_server(process, base_url)
            verify_database(db_path)

            print("PASS: Application health verified")
            print("PASS: Isolated database verified")

            command = [
                sys.executable,
                "-m",
                "pytest",
                "tests/",
                "--browser",
                "chromium",
                f"--html={report_dir / 'regression.html'}",
                "--self-contained-html",
                f"--alluredir={report_dir / 'allure-results'}",
                f"--output={report_dir / 'test-results'}",
                "--screenshot",
                "only-on-failure",
                "--tracing",
                "retain-on-failure",
                "--durations=10",
                "-v"
            ]

            if args.mode == "cross-browser":
                command.extend([
                    "--browser", "firefox",
                    "--browser", "webkit"
                ])

            if args.mode != "sequential":
                command.extend([
                    "-n", str(args.workers),
                    "--dist", "loadscope"
                ])

            print("\n========== REGRESSION EXECUTION ==========")

            status = subprocess.call(
                command,
                cwd=ROOT,
                env=env
            )

            verify_database(db_path)

            print("PASS: Post-execution database integrity")

    except KeyboardInterrupt:
        print("\nAutomation interrupted")
        status = 130

    except Exception as error:
        print(f"\nERROR: {error}")
        status = 1

    finally:
        stop_process(process)
        print("PASS: Owned automation server stopped")

        if args.keep_db:
            print("Database retained:", db_path)
        else:
            shutil.rmtree(runtime_dir)
            print("PASS: Temporary database cleaned")

        print("\n========== EXECUTION SUMMARY ==========")
        print("Mode:", args.mode)
        print("Exit code:", status)
        print("Total runtime:", round(time.monotonic() - started, 2), "s")
        print("Reports:", report_dir)
        print("Original banking.db was not targeted")

    # Generate Allure even when regression tests fail.
    try:
        from reporting.build_report import build_report

        build_report(report_dir, args.mode)

    except Exception as error:
        print(f"ERROR: Allure generation failed: {error}")

        if status == 0:
            status = 1

    print("Final exit code:", status)

    if args.open_report:
        html_report = report_dir / "regression.html"

        if html_report.is_file():
            import webbrowser
            webbrowser.open(html_report.as_uri())

    return status


if __name__ == "__main__":
    sys.exit(main())
