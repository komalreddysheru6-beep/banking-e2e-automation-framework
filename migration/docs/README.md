# Selenium to Playwright Migration

## Objective

Evaluate migration from Selenium WebDriver to Playwright
for the RDR2 Bank simulated banking application.

## Migrated Scenarios

1. Homepage validation
2. Customer registration
3. Valid login
4. Invalid login
5. Account creation
6. Fund deposit
7. Fund transfer
8. Customer logout

## Challenges Resolved

- Selenium click interception during registration.
- Selenium click interception during fund transfer.
- Browser viewport and scrolling synchronization.
- Stale element handling.
- Click-target readiness verification.

## Solutions Implemented

- Reusable Selenium Page Object Model.
- Explicit waits and bounded click retries.
- Scroll-to-element synchronization.
- Native WebDriver clicks.
- Playwright automatic waiting.
- Isolated browser contexts.
- Automated database and server lifecycle.
- Automated performance benchmarking.

## Verified Results

- Selenium average runtime: 19.32 seconds.
- Playwright average runtime: 12.18 seconds.
- Runtime reduction: 36.96%.
- Speedup: 1.59x.
- Successful test executions: 48/48.

## Execution

Run Selenium:

    python -m migration.run_migration --framework selenium

Run Playwright:

    python -m migration.run_migration --framework playwright

Run benchmark:

    python -m migration.benchmarks.compare_frameworks

## Limitations

The benchmark compares implemented framework architectures.
Selenium creates a browser session per test, whereas
Playwright reuses a browser with isolated contexts.

Results are based on three runs per framework on a local
MacBook Air and are not universal performance guarantees.

This is an independent personal portfolio project using
a simulated banking application.
