import os
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent

BASE_URL = os.getenv(
    "BANK_BASE_URL",
    "http://127.0.0.1:8000"
).rstrip("/")

API_URL = f"{BASE_URL}/api"

DEFAULT_TIMEOUT = 15000
API_TIMEOUT = 15

REPORT_DIR = ROOT_DIR / "reports"
SCREENSHOT_DIR = ROOT_DIR / "screenshots"

TEST_PASSWORD = "AutomationTest@2026"
