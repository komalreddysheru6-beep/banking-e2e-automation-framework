# RDR2 Bank Automation Migration Benchmark

## Execution Results

| Metric | Selenium | Playwright |
|---|---:|---:|
| Benchmark runs | 3 | 3 |
| Passed executions | 24 | 24 |
| Average runtime | 19.32s | 12.18s |
| Median runtime | 19.16s | 12.09s |
| Minimum runtime | 19.13s | 11.88s |
| Maximum runtime | 19.66s | 12.56s |
| Standard deviation | 0.3s | 0.35s |

## Performance Findings

- Runtime reduction: 36.96%
- Execution speedup: 1.59x
- Average seconds saved: 7.14
- Total test executions: 48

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
