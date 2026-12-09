#!/usr/bin/env bash

set -e

cd "$(dirname "$0")/.."

mkdir -p .test_runtime

HISTORY=".test_runtime/allure-history"
BUILD_FILE=".test_runtime/build-number"

BUILD=1

if [ -f "$BUILD_FILE" ]; then
    BUILD=$(cat "$BUILD_FILE")
fi

BUILD=$((BUILD + 1))

echo "$BUILD" > "$BUILD_FILE"
export BUILD_ORDER="$BUILD"

if [ -d allure-report/history ]; then
    mkdir -p "$HISTORY"
    cp -R allure-report/history/. "$HISTORY/"
fi

STATUS=0

python -m pytest tests/ \
    --browser chromium \
    --alluredir=allure-results \
    --clean-alluredir \
    --html=reports/complete_regression.html \
    --self-contained-html \
    --screenshot only-on-failure \
    --tracing retain-on-failure \
    -v || STATUS=$?

if [ -d "$HISTORY" ]; then
    mkdir -p allure-results/history
    cp -R "$HISTORY/." allure-results/history/
fi

./reporting/generate_report.sh

exit "$STATUS"
