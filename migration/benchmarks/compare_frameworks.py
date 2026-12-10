import json
import re
import statistics
import subprocess
import sys

from datetime import datetime
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
RUNS = 3

timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

REPORT_DIR = (
    ROOT / "reports" / "migration" / "benchmarks" / timestamp
)

REPORT_DIR.mkdir(parents=True, exist_ok=True)

results = {
    "selenium": [],
    "playwright": []
}


def execute(framework, run_number):
    print(
        f"\n========== {framework.upper()} "
        f"RUN {run_number}/{RUNS} ==========",
        flush=True
    )

    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "migration.run_migration",
            "--framework",
            framework
        ],
        cwd=ROOT,
        capture_output=True,
        text=True
    )

    output = result.stdout + "\n" + result.stderr

    log_file = REPORT_DIR / f"{framework}_{run_number}.log"
    log_file.write_text(output)

    print(output)

    if result.returncode != 0:
        raise RuntimeError(
            f"{framework} run {run_number} failed. "
            f"See {log_file}"
        )

    runtime = re.search(
        r"Runtime:\s*([\d.]+)\s*seconds",
        output
    )

    passed = re.search(r"\b8 passed\b", output)

    if not runtime or not passed:
        raise RuntimeError(
            "Expected runtime or eight passing tests not found"
        )

    duration = float(runtime.group(1))
    results[framework].append(duration)

    return duration


for run in range(1, RUNS + 1):
    order = (
        ["selenium", "playwright"]
        if run % 2
        else ["playwright", "selenium"]
    )

    for framework in order:
        execute(framework, run)


summary = {}

for framework, durations in results.items():
    summary[framework] = {
        "runs": RUNS,
        "tests_passed": RUNS * 8,
        "durations_seconds": durations,
        "average_seconds": round(statistics.mean(durations), 2),
        "median_seconds": round(statistics.median(durations), 2),
        "minimum_seconds": min(durations),
        "maximum_seconds": max(durations),
        "standard_deviation": round(
            statistics.stdev(durations), 2
        )
    }


selenium_avg = statistics.mean(results["selenium"])
playwright_avg = statistics.mean(results["playwright"])

reduction = (
    (selenium_avg - playwright_avg) / selenium_avg
) * 100

speedup = selenium_avg / playwright_avg

summary["comparison"] = {
    "runtime_reduction_percent": round(reduction, 2),
    "speedup_factor": round(speedup, 2),
    "seconds_saved": round(selenium_avg - playwright_avg, 2),
    "total_test_executions": RUNS * 8 * 2
}

json_file = REPORT_DIR / "benchmark_results.json"

json_file.write_text(
    json.dumps(summary, indent=4)
)

markdown = f"""# RDR2 Bank Automation Migration Benchmark

## Execution Results

| Metric | Selenium | Playwright |
|---|---:|---:|
| Benchmark runs | {RUNS} | {RUNS} |
| Passed executions | {RUNS * 8} | {RUNS * 8} |
| Average runtime | {selenium_avg:.2f}s | {playwright_avg:.2f}s |
| Median runtime | {summary['selenium']['median_seconds']}s | {summary['playwright']['median_seconds']}s |
| Minimum runtime | {min(results['selenium'])}s | {min(results['playwright'])}s |
| Maximum runtime | {max(results['selenium'])}s | {max(results['playwright'])}s |
| Standard deviation | {summary['selenium']['standard_deviation']}s | {summary['playwright']['standard_deviation']}s |

## Performance Findings

- Runtime reduction: {reduction:.2f}%
- Execution speedup: {speedup:.2f}x
- Average seconds saved: {selenium_avg - playwright_avg:.2f}
- Total test executions: {RUNS * 8 * 2}

## Methodology

- Same simulated banking application.
- Same eight functional scenarios.
- Google Chrome in headless mode.
- Sequential test execution.
- Isolated database for every suite execution.
- Alternating framework execution order.
- Selenium creates a browser session per test.
- Playwright reuses a browser with isolated contexts.

Results represent the implemented framework architectures,
not an isolated comparison of browser automation engines.
"""

(REPORT_DIR / "benchmark_report.md").write_text(markdown)

print("\n========== FINAL BENCHMARK RESULTS ==========")
print(json.dumps(summary, indent=4))
print("\nPASS: Benchmark JSON generated")
print("PASS: Benchmark Markdown report generated")
print("Reports:", REPORT_DIR)
