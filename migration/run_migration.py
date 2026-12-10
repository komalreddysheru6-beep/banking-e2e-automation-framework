import argparse
import os
import socket
import subprocess
import sys
import tempfile
import time

from datetime import datetime
from pathlib import Path

import requests


ROOT = Path(__file__).resolve().parent.parent


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--framework",
        choices=["selenium", "playwright"],
        default="selenium"
    )
    args = parser.parse_args()

    folder = {
        "selenium": "selenium_legacy",
        "playwright": "playwright_modern"
    }[args.framework]

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    report_dir = ROOT / "reports" / "migration" / timestamp
    report_dir.mkdir(parents=True)

    runtime = ROOT / ".test_runtime"
    runtime.mkdir(exist_ok=True)

    with tempfile.TemporaryDirectory(
        prefix="migration_", dir=runtime
    ) as directory:

        database = Path(directory) / "migration.db"

        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            port = sock.getsockname()[1]

        url = f"http://127.0.0.1:{port}"

        env = os.environ.copy()
        env.update({
            "DATABASE_URL": f"sqlite:///{database}",
            "BANK_TEST_DB": str(database),
            "BANK_BASE_URL": url,
            "PYTEST_BASE_URL": url
        })

        print("Framework:", args.framework, flush=True)
        print("Server:", url, flush=True)
        print("Isolated database:", database, flush=True)

        with (report_dir / "server.log").open("w") as log:

            server = subprocess.Popen(
                [
                    sys.executable, "-m", "uvicorn",
                    "app.main:app",
                    "--host", "127.0.0.1",
                    "--port", str(port),
                    "--workers", "1"
                ],
                cwd=ROOT,
                env=env,
                stdout=log,
                stderr=subprocess.STDOUT
            )

            try:
                for _ in range(60):
                    if server.poll() is not None:
                        raise RuntimeError("Server exited during startup")

                    try:
                        response = requests.get(
                            f"{url}/health", timeout=1
                        )
                        if (
                            response.status_code == 200
                            and response.json()["status"] == "healthy"
                        ):
                            break
                    except requests.RequestException:
                        pass

                    time.sleep(0.5)
                else:
                    raise RuntimeError("Server startup timeout")

                print("PASS: Isolated server healthy", flush=True)

                command = [
                    sys.executable, "-m", "pytest",
                    str(ROOT / "migration" / folder),
                    "-v",
                    "--durations=10",
                    f"--html={report_dir / 'regression.html'}",
                    "--self-contained-html"
                ]

                start = time.perf_counter()

                result = subprocess.run(
                    command,
                    cwd=ROOT,
                    env=env
                )

                duration = time.perf_counter() - start

                print("\n========== MIGRATION SUMMARY ==========")
                print("Framework:", args.framework)
                print("Runtime:", round(duration, 2), "seconds")
                print("Exit code:", result.returncode)
                print("Report:", report_dir / "regression.html")

                return result.returncode

            finally:
                if server.poll() is None:
                    server.terminate()
                    try:
                        server.wait(timeout=10)
                    except subprocess.TimeoutExpired:
                        server.kill()
                        server.wait()

                print("PASS: Owned migration server stopped")
                print("Temporary database scheduled for cleanup")


if __name__ == "__main__":
    raise SystemExit(main())
