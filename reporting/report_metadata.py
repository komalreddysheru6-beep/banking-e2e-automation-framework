import json
import os
import platform
import shutil

from pathlib import Path
from importlib.metadata import version

ROOT = Path(__file__).resolve().parent.parent

RESULTS = Path(
    os.getenv("ALLURE_RESULTS_DIR", str(ROOT / "allure-results"))
).resolve()

RESULTS.mkdir(parents=True, exist_ok=True)

environment = {
    "Project": "RDR2 Bank",
    "Application": "Digital Banking Simulator",
    "Framework": "Hybrid E2E Automation",
    "Language": "Python",
    "Python_Version": platform.python_version(),
    "Operating_System": platform.system(),
    "OS_Version": platform.release(),
    "Architecture": platform.machine(),
    "PyTest": version("pytest"),
    "Playwright": version("playwright"),
    "FastAPI": version("fastapi"),
    "Database": "SQLite",
    "API_Testing": "Requests",
    "BDD": "PyTest-BDD",
    "Reporting": "Allure and PyTest HTML",
    "Execution_Mode": os.getenv("EXECUTION_MODE", "Manual"),
    "Execution_Environment": os.getenv(
        "TEST_ENVIRONMENT", "Local Automation"
    ),
}

(RESULTS / "environment.properties").write_text(
    "\n".join(
        f"{key}={value}"
        for key, value in environment.items()
    ) + "\n",
    encoding="utf-8"
)

executor = {
    "name": "PyTest Automation Engine",
    "type": os.getenv("EXECUTOR_TYPE", "local"),
    "buildName": os.getenv(
        "BUILD_NAME", "RDR2 Bank Regression Suite"
    ),
    "reportName": "RDR2 Bank | Automation Command Center",
    "buildOrder": int(os.getenv("BUILD_ORDER", "1"))
}

(RESULTS / "executor.json").write_text(
    json.dumps(executor, indent=2),
    encoding="utf-8"
)

shutil.copy2(
    ROOT / "reporting" / "categories.json",
    RESULTS / "categories.json"
)

print("PASS: Environment metadata")
print("PASS: Executor metadata")
print("PASS: Custom report name")
print("PASS: Nine custom defect categories installed")
