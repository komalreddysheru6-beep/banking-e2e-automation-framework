import os
import uuid

import pytest
import requests

from selenium import webdriver
from selenium.webdriver.chrome.options import Options

from migration.selenium_legacy.login_page import SeleniumLoginPage


@pytest.fixture(scope="session")
def application_url():
    url = os.environ["BANK_BASE_URL"].rstrip("/")
    response = requests.get(f"{url}/health", timeout=10)
    response.raise_for_status()
    assert response.json()["status"] == "healthy"
    return url


@pytest.fixture
def driver(application_url):
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--window-size=1440,900")

    browser = webdriver.Chrome(options=options)
    browser.set_page_load_timeout(30)

    try:
        yield browser
    finally:
        browser.quit()


@pytest.fixture
def customer_data():
    return {
        "full_name": "Migration Test Customer",
        "email": f"migration.{uuid.uuid4().hex}@example.com",
        "password": "AutomationTest@2026"
    }


@pytest.fixture
def registered_customer(application_url, customer_data):
    response = requests.post(
        f"{application_url}/api/auth/register",
        json=customer_data,
        timeout=15
    )
    assert response.status_code == 201, response.text
    return customer_data


@pytest.fixture
def logged_in_driver(driver, application_url, registered_customer):
    login = SeleniumLoginPage(driver, application_url)
    login.navigate()
    login.login(
        registered_customer["email"],
        registered_customer["password"]
    )
    login.assert_login_success()
    return driver


@pytest.fixture
def api_session(application_url, registered_customer):
    with requests.Session() as session:
        response = session.post(
            f"{application_url}/api/auth/login",
            json={
                "email": registered_customer["email"],
                "password": registered_customer["password"]
            },
            timeout=15
        )

        assert response.status_code == 200

        session.headers.update({
            "Authorization": f"Bearer {response.json()['access_token']}"
        })

        try:
            yield session
        finally:
            session.post(
                f"{application_url}/api/auth/logout",
                timeout=15
            )


@pytest.fixture
def accounts(application_url, api_session):
    created = []

    for account_type in ["SAVINGS", "CURRENT"]:
        response = api_session.post(
            f"{application_url}/api/accounts",
            json={"account_type": account_type},
            timeout=15
        )
        assert response.status_code == 201, response.text
        created.append(response.json())

    return created
