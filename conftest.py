import uuid
import pytest
import requests

from config.settings import (
    BASE_URL,
    API_URL,
    API_TIMEOUT,
    DEFAULT_TIMEOUT,
    TEST_PASSWORD
)


@pytest.fixture(scope="session")
def app_url():
    return BASE_URL


@pytest.fixture(scope="session", autouse=True)
def verify_application_health():
    response = requests.get(
        f"{BASE_URL}/health",
        timeout=API_TIMEOUT
    )
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


@pytest.fixture
def api_session():
    with requests.Session() as session:
        yield session


@pytest.fixture
def customer_data():
    return {
        "full_name": "Automation Customer",
        "email": f"automation.{uuid.uuid4().hex}@example.com",
        "password": TEST_PASSWORD
    }


@pytest.fixture
def registered_customer(api_session, customer_data):
    response = api_session.post(
        f"{API_URL}/auth/register",
        json=customer_data,
        timeout=API_TIMEOUT
    )

    assert response.status_code == 201, response.text

    return customer_data


@pytest.fixture
def authenticated_api(api_session, registered_customer):
    response = api_session.post(
        f"{API_URL}/auth/login",
        json={
            "email": registered_customer["email"],
            "password": registered_customer["password"]
        },
        timeout=API_TIMEOUT
    )

    assert response.status_code == 200, response.text

    api_session.headers.update({
        "Authorization": f"Bearer {response.json()['access_token']}"
    })

    try:
        yield api_session
    finally:
        api_session.post(
            f"{API_URL}/auth/logout",
            timeout=API_TIMEOUT
        )


@pytest.fixture
def banking_accounts(authenticated_api):
    accounts = []

    for account_type in ["SAVINGS", "CURRENT"]:
        response = authenticated_api.post(
            f"{API_URL}/accounts",
            json={"account_type": account_type},
            timeout=API_TIMEOUT
        )

        assert response.status_code == 201, response.text

        accounts.append(response.json())

    return accounts


@pytest.fixture
def funded_accounts(authenticated_api, banking_accounts):
    savings, current = banking_accounts

    response = authenticated_api.post(
        f"{API_URL}/transactions/deposit/{savings['account_number']}",
        json={"amount_paise": 1000000},
        timeout=API_TIMEOUT
    )

    assert response.status_code == 201, response.text

    savings["balance_paise"] = 1000000

    return savings, current


@pytest.fixture
def banking_page(page):
    page.set_default_timeout(DEFAULT_TIMEOUT)
    return page


@pytest.fixture
def logged_in_page(banking_page, registered_customer):
    from pages.login_page import LoginPage

    login = LoginPage(banking_page)
    login.navigate()

    login.login(
        registered_customer["email"],
        registered_customer["password"]
    )

    login.assert_login_success()

    return banking_page


@pytest.fixture
def banking_client(api_session):
    from api_clients.banking_client import BankingClient

    return BankingClient(api_session)


@pytest.fixture
def authenticated_client(authenticated_api):
    from api_clients.banking_client import BankingClient

    return BankingClient(authenticated_api)


@pytest.fixture
def db_client():
    from database.db_client import DatabaseClient

    return DatabaseClient()


@pytest.fixture
def second_customer(db_client):
    from api_clients.banking_client import BankingClient

    client = BankingClient()

    customer = {
        "full_name": "Second Automation Customer",
        "email": f"receiver.{uuid.uuid4().hex}@example.com",
        "password": TEST_PASSWORD
    }

    try:
        registration = client.register(customer)
        assert registration.status_code == 201

        login = client.login(
            customer["email"], customer["password"]
        )
        assert login.status_code == 200

        client.authenticate(login.json()["access_token"])

        account = client.create_account("SAVINGS")
        assert account.status_code == 201

        yield {
            "customer": customer,
            "account": account.json(),
            "client": client
        }
    finally:
        try:
            client.logout()
        finally:
            client.close()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    import json
    import hashlib
    from config.settings import REPORT_DIR
    from ai_assistant.failure_analyzer import FailureAnalyzer

    outcome = yield
    report = outcome.get_result()

    if report.failed:
        analyzer = FailureAnalyzer()

        analysis = analyzer.analyze(
            item.nodeid,
            str(report.longrepr)
        )

        analysis["phase"] = report.when
        analysis["ai_prompt"] = analyzer.generate_prompt(
            analysis
        )

        output_dir = REPORT_DIR / "ai" / "failures"
        output_dir.mkdir(parents=True, exist_ok=True)

        identifier = hashlib.sha256(
            item.nodeid.encode()
        ).hexdigest()[:16]

        output_file = output_dir / (
            f"{identifier}_{report.when}.json"
        )

        output_file.write_text(
            json.dumps(analysis, indent=2),
            encoding="utf-8"
        )


# Project-level base URL fixture for PyTest compatibility.
@pytest.fixture(scope="session")
def base_url(pytestconfig):
    """Resolve the application URL for Playwright browser contexts."""
    return (
        pytestconfig.getoption("--base-url", default=None)
        or pytestconfig.getini("base_url")
        or BASE_URL
    )
