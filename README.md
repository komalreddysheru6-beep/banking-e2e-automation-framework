# RDR2 Bank — Banking E2E Automation Framework

[![RDR2 Bank Automation CI](https://github.com/komalreddysheru6-beep/banking-e2e-automation-framework/actions/workflows/banking-ci.yml/badge.svg?branch=main)](https://github.com/komalreddysheru6-beep/banking-e2e-automation-framework/actions)


A comprehensive Python-based software testing and
automation framework for a simulated digital banking
application.

This personal SDET portfolio project demonstrates
UI automation, REST API testing, database validation,
BDD, data-driven testing, cross-browser execution,
Selenium-to-Playwright migration, Docker containerization
and automated reporting.

## Verified Project Results

| Metric | Result |
|---|---|
| Core regression tests | 82/82 passed |
| Cross-browser executions | 114/114 passed |
| Selenium migration scenarios | 8/8 passed |
| Playwright migration scenarios | 8/8 passed |
| Migration benchmark executions | 48/48 passed |
| Migration runtime reduction | 36.96% |
| Parallel runtime reduction | 40.63% |
| Docker regression execution | 18.51 seconds |
| Docker lifecycle runtime | 20.81 seconds |
| Docker regression exit code | 0 |
| Allure test categories | 7 |
| Custom defect categories | 9 |

Performance measurements were collected in the local
development environment and are not universal benchmarks.

## Technology Stack

| Layer | Technologies |
|---|---|
| Programming | Python |
| Application | FastAPI, Uvicorn |
| Frontend | HTML, CSS, JavaScript |
| Database | SQLite, SQLAlchemy |
| Test framework | PyTest |
| UI automation | Playwright, Selenium |
| API automation | Requests, REST API |
| Design pattern | Page Object Model |
| BDD | PyTest-BDD, Gherkin |
| Parallel execution | PyTest-xdist |
| Reporting | Allure, PyTest HTML |
| Containerization | Docker, Docker Compose |
| CI automation | GitHub Actions |
| Version control | Git |

## Architecture

```mermaid
flowchart TD
    A[GitHub Actions] --> B[Docker Automation Environment]
    B --> C[Automation Runner]
    C --> D[PyTest Parallel Execution]
    C --> E[Isolated FastAPI Server]
    E --> F[Temporary SQLite Database]
    D --> G[Playwright UI Tests]
    D --> H[REST API Tests]
    D --> I[Database Validation]
    D --> J[BDD and Data-Driven Tests]
    D --> K[End-to-End Tests]
    D --> L[AI-Assisted Testing Utilities]
    G --> M[Banking Application]
    H --> M
    M --> F
    I --> F
    D --> N[Allure and HTML Reports]
    N --> O[CI Build Artifacts]
```

## Banking Application Features

- Customer registration and authentication
- Savings and current account creation
- Fund deposits and withdrawals
- Fund transfers between accounts
- Transaction history and filtering
- Account balance validation
- Session management
- Account ownership validation
- Atomic transaction handling

## Automation Coverage

| Test Category | Test Count |
|---|---:|
| REST API Automation | 30 |
| UI Automation | 14 |
| Database Validation | 11 |
| AI-Assisted Testing Utilities | 10 |
| Data-Driven Automation | 8 |
| End-to-End Automation | 5 |
| BDD Automation | 4 |
| Total | 82 |

## Framework Capabilities

- Reusable Page Object Model
- Centralized environment configuration
- Reusable REST API client
- PyTest fixtures and test data management
- Positive and negative test scenarios
- Boundary value analysis
- SQL-based database verification
- Transaction rollback validation
- Cross-customer security validation
- Parallel and cross-browser execution
- Automatic server lifecycle management
- Isolated temporary test databases
- Screenshot and trace collection on UI failures
- Automated HTML and Allure reporting
- Historical Allure execution trends
- Rule-based failure classification
- AI-ready test prompt generation

## Getting Started

### Prerequisites

- Git
- Python 3.14
- Docker Desktop or compatible Docker engine
- Docker Compose
- Java and Allure CLI for local Allure reporting

### Local Installation

```bash
python -m venv venv
source venv/bin/activate
python -m pip install -r requirements.txt
python -m playwright install
```

### Run Local Regression

```bash
python run_automation.py --mode parallel --workers 2
```

### Sequential Execution

```bash
python run_automation.py --mode sequential
```

### Cross-Browser Execution

```bash
python run_automation.py --mode cross-browser --workers 2
```

Supported browsers:

- Chromium
- Firefox
- WebKit

## Docker Execution

### Start Banking Application

```bash
docker compose build banking
docker compose up -d banking
```

Application: http://127.0.0.1:8001

Health endpoint: http://127.0.0.1:8001/health

### Build Automation Environment

```bash
docker compose --profile testing build automation
```

### Execute Containerized Regression

```bash
docker compose --profile testing run --rm --no-deps automation
```

The automation container creates an independent test
server and temporary database. It does not target
the persistent banking application database.

### Stop Banking Application

```bash
docker compose down
```

## Selenium-to-Playwright Migration

Eight equivalent banking scenarios were implemented
using Selenium and Playwright.

Three benchmark runs were completed for each framework.

| Metric | Selenium | Playwright |
|---|---:|---:|
| Average runtime | 19.32s | 12.18s |
| Scenarios per run | 8 | 8 |
| Successful benchmark executions | 24/24 | 24/24 |

Measured runtime reduction: 36.96%.

The benchmark includes framework-specific browser
lifecycle differences and is not an isolated comparison
of browser engine performance.

See [Migration Documentation](migration/docs/README.md)
and [Benchmark Results](migration/docs/BENCHMARK_RESULTS.md).

## Parallel Execution Benchmark

| Execution Mode | Runtime |
|---|---:|
| Sequential | 29.63s |
| Parallel, two workers | 17.59s |

Measured runtime reduction: 40.63%.

## Reporting

The framework generates:

- Self-contained PyTest HTML reports
- Customized Allure dashboards
- Environment and executor metadata
- Test suite classifications
- Nine custom defect categories
- Historical execution trends
- Failure screenshots and Playwright traces

Reports are stored in timestamped directories under
reports/.

Serve an Allure report over HTTP:

```bash
allure open reports/<run-id>/allure-report
```

Optional local wallpaper assets are not required.
A portable reporting theme is available.

## GitHub Actions

The CI workflow is configured to execute on:

- Pushes to main and develop
- Pull requests targeting main and develop
- Manual workflow dispatch

Pipeline stages:

1. Source checkout
2. Docker environment validation
3. Banking application build
4. Application health verification
5. Automation image build
6. Parallel regression execution
7. Report artifact upload
8. Docker environment cleanup

Hosted GitHub Actions execution verified successfully on the develop branch: 82/82 tests passed, zero failures and a total pipeline duration of 3m 27s.

## Technical Challenges Resolved

| Challenge | Resolution |
|---|---|
| Selenium click interception | Explicit waits, viewport scrolling and click readiness validation |
| PyTest fixture deprecation | Project-level base URL fixture |
| Test database contamination risk | Isolated temporary databases |
| Manual report generation | Automated Allure reporting pipeline |
| Docker daemon unavailable | Docker Desktop startup and connectivity verification |
| Missing libatomic.so.1 | Installed Linux libatomic1 dependency |
| Allure file protocol loading error | HTTP-based report serving |

## Additional Documentation

- [Docker Integration](docs/DOCKER.md)
- [Migration Framework](migration/docs/README.md)
- [Migration Benchmark](migration/docs/BENCHMARK_RESULTS.md)

## Limitations

- This is a simulated banking application, not a
  production financial system.
- Authentication uses in-memory session tokens.
- AI-assisted utilities generate prompts and perform
  rule-based analysis; no live LLM integration is required.
- Containerized Chromium regression is verified.
- Containerized cross-browser and Selenium execution
  require separate validation.
- Hosted CI regression verified on GitHub Actions. Final main branch validation follows dependency updates.
- Performance results are environment-specific.

## Disclaimer

This project is an independent educational and personal
portfolio implementation. It does not represent a real
bank, commercial banking platform or professional client
engagement. All test customers and financial transactions
are simulated.

The project is not affiliated with Rockstar Games or
any financial institution.

## Author

Komal Reddy Sheru

Python Automation | SDET | Software Quality Engineering
