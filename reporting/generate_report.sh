#!/usr/bin/env bash

set -e

cd "$(dirname "$0")/.."

echo "========== RDR2 BANK REPORTING =========="

if [ -z "$(find allure-results -name '*-result.json' -print -quit)" ]; then
    echo "ERROR: No Allure test results found"
    exit 1
fi

python reporting/report_metadata.py
python reporting/organize_results.py

allure generate allure-results \
    --clean \
    -o allure-report

python reporting/customize_allure.py

echo "PASS: RDR2 Bank report generated"

allure open allure-report
