import os
import json
import re
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parent.parent
RESULTS = Path(
    os.getenv("ALLURE_RESULTS_DIR", str(ROOT / "allure-results"))
).resolve()

MAPPING = {
    "test_auth_api": (
        "REST API Automation",
        "Authentication"
    ),
    "test_accounts_api": (
        "REST API Automation",
        "Account Management"
    ),
    "test_transactions_api": (
        "REST API Automation",
        "Financial Transactions"
    ),
    "test_history_api": (
        "REST API Automation",
        "Transaction History"
    ),
    "test_data_driven": (
        "Data-Driven Automation",
        "Boundary Value Analysis"
    ),
    "test_smoke": (
        "UI Automation",
        "Smoke Testing"
    ),
    "test_banking": (
        "UI Automation",
        "Banking Workflows"
    ),
    "test_database": (
        "Database Validation",
        "SQL Data Integrity"
    ),
    "test_transaction_rollback": (
        "Database Validation",
        "Transaction Atomicity"
    ),
    "test_banking_e2e": (
        "End-to-End Automation",
        "Banking and Security"
    ),
    "test_banking_bdd": (
        "BDD Automation",
        "Banking Business Scenarios"
    ),
    "test_ai_utilities": (
        "AI-Assisted Testing Utilities",
        "Test Generation and Failure Analysis"
    ),
}

REPLACE_LABELS = {
    "parentSuite",
    "suite",
    "subSuite",
    "epic",
    "feature",
    "story",
}

counts = Counter()
updates = []
unmatched = []

files = sorted(RESULTS.glob("*-result.json"))

if not files:
    raise SystemExit("ERROR: No Allure results found")

for file in files:
    data = json.loads(file.read_text(encoding="utf-8"))

    full_name = data.get("fullName", "")
    labels = data.get("labels", [])

    package = next(
        (
            label["value"]
            for label in labels
            if label["name"] == "package"
        ),
        ""
    )

    parts = re.split(r"[.#:/\\]+", package or full_name)

    module = next(
        (part for part in parts if part in MAPPING),
        None
    )

    if module is None:
        unmatched.append(full_name)
        continue

    suite, feature = MAPPING[module]

    data["labels"] = [
        label for label in labels
        if label["name"] not in REPLACE_LABELS
    ]

    data["labels"].extend([
        {"name": "parentSuite", "value": suite},
        {"name": "suite", "value": feature},
        {"name": "epic", "value": "RDR2 Digital Banking"},
        {"name": "feature", "value": feature},
        {"name": "story", "value": suite},
    ])

    counts[suite] += 1
    updates.append((file, data))

if unmatched:
    print("ERROR: Unclassified tests:")
    for name in unmatched:
        print(name)
    raise SystemExit("No result files modified")

for file, data in updates:
    file.write_text(
        json.dumps(data, indent=2, ensure_ascii=False),
        encoding="utf-8"
    )

print("\n========== ALLURE SUITE CLASSIFICATION ==========\n")

for suite, count in sorted(counts.items()):
    print(f"{suite:<35} {count:>3}")

print("-" * 45)
print(f"Total classified: {sum(counts.values())}/{len(files)}")
print("PASS: Professional suite classification completed")
