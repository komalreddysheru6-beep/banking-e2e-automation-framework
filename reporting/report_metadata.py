import json
import platform
import os

from pathlib import Path
from importlib.metadata import version

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "allure-results"

RESULTS.mkdir(exist_ok=True)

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
    "Execution_Environment": os.getenv(
        "TEST_ENVIRONMENT", "Local Automation"
    )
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
    "type": "local",
    "buildName": "RDR2 Bank Regression Suite",
    "reportName": "RDR2 Bank | Automation Command Center",
    "buildOrder": int(os.getenv("BUILD_ORDER", "1"))
}

(RESULTS / "executor.json").write_text(
    json.dumps(executor, indent=2),
    encoding="utf-8"
)

print("PASS: Environment metadata")
print("PASS: Executor metadata")
print("PASS: Custom report name")

categories = [
    {
        "name": "Infrastructure and Timeout Failures",
        "matchedStatuses": ["failed", "broken"],
        "messageRegex": "(?is).*(timeout|timed out|connection refused).*"
    },
    {
        "name": "Database and Transaction Failures",
        "matchedStatuses": ["failed", "broken"],
        "messageRegex": "(?is).*(sqlite|integrityerror|rollback|database).*"
    },
    {
        "name": "Authentication and Security Failures",
        "matchedStatuses": ["failed", "broken"],
        "messageRegex": "(?is).*(unauthorized|forbidden|authentication).*"
    },
    {
        "name": "UI Locator Failures",
        "matchedStatuses": ["failed", "broken"],
        "messageRegex": "(?is).*(locator|strict mode violation).*"
    },
    {
        "name": "Business Logic and Assertion Failures",
        "matchedStatuses": ["failed"],
        "messageRegex": "(?is).*(assertionerror|assert |expected).*"
    },
    {
        "name": "Other Test Failures",
        "matchedStatuses": ["failed", "broken"]
    }
]

(RESULTS / "categories.json").write_text(
    json.dumps(categories, indent=2),
    encoding="utf-8"
)

print("PASS: Custom failure categories configured")

import shutil

shutil.copy2(
    ROOT / "reporting" / "categories.json",
    RESULTS / "categories.json"
)

print("PASS: Nine custom defect categories installed")

import shutil

shutil.copy2(
    ROOT / "reporting" / "categories.json",
    RESULTS / "categories.json"
)

print("PASS: Nine custom defect categories installed")
